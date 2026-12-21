"""Generate a Soundodger 2 level for Ya Mama (Fatboy Slim), 8 emitters, chaotic."""
import random, numpy as np, os, shutil

random.seed(7)
BPM = 118.7
FB = 0.389
P = 60 / BPM
LENGTH = 338.268
OUT = "/home/user/etwnbrbr/sd2/[] Fatboy Slim - Ya Mama"

def T(beat):
    return round(FB + beat * P, 3)

def f(x):
    s = ("%.3f" % x).rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s

bullets, events, filters, clears, domes, angles, books = [], [], [], [], [], [], []
ALL = "1-8"
ODD, EVEN = "1,3,5,7", "2,4,6,8"
SINGLE = [str(i) for i in range(1, 9)]
OPP = ["1,5", "2,6", "3,7", "4,8"]

def B(beat, typ, en=ALL, patt="normal", aim="center", lyr=1, **kw):
    a = dict(time=f(T(beat)), en=en, patt=patt, type=typ)
    if "col" in kw: a["col"] = str(kw.pop("col"))
    a["aim"] = aim
    for k in ("dur", "rate", "life", "offset", "amt", "speed", "spread", "pep", "bounces", "size"):
        if k in kw: a[k] = kw.pop(k)
    a.update({k: v for k, v in kw.items()})
    a["lyr"] = str(lyr)
    bullets.append(a)

def E(beat, typ, val, ease=True):
    a = dict(type=typ, time=f(T(beat) if not isinstance(beat, tuple) else beat[0]), val=f(val))
    if ease: a["out"] = "True"
    events.append(a)

def pulse(beat, typ, hit, rest, back=0.5):
    E(beat, typ, hit, ease=False)
    E(beat + back, typ, rest)

# ---------------------------------------------------------------- patterns
def kick(b, intensity):
    typ = random.choice(["plus", "arrow"])
    n = 2 + intensity
    B(b, typ, ALL, amt=f"{n},1", spread=f"{20 + 8 * intensity},0",
      speed=f"{5 + intensity},5", size="1.3,1", col=2, lyr=1)

def snare(b, intensity, flip):
    B(b, "arrow", ODD if flip else EVEN, patt="burst", amt=f"{4 + intensity},1",
      spread=f"{50 + 10 * intensity},0", speed=f"{6 + intensity},5", size="2,1", col=3, lyr=2)

def hat(b, i):
    B(b, "plus", SINGLE[i % 8], amt="2,1", spread="10,0", speed="9,5",
      size="0.5,0.5", col=4, lyr=3)

def sweep(b, beats, flip, typ="arrow"):
    a, z = (-70, 70) if flip else (70, -70)
    B(b, typ, random.choice(OPP), patt="stream", dur=f(beats * P), rate="0.05",
      offset=f"{a},{z}", speed="6,8", size="1,2", col=4, lyr=4)

def homing_volley(b):
    B(b, "homing", random.choice([ODD, EVEN]), aim="player", life="3",
      amt="3,1", spread="15,0", speed="8,5", size="2,1", col=2, lyr=5)

def impact(b):
    B(b, "bubble", ALL, patt="burst", amt="8,1", spread="360,0", speed="4,1.5",
      size="2.5,2.5", col=2, lyr=6)
    B(b, "ripple", ALL, offset="180,0", speed="4.5,5", pep="-1,5", size="4,4", col=4, lyr=6)

def laser(b, beats=1):
    B(b, "laser", random.choice(OPP), patt="stream", aim="world", dur=f(beats * P * 0.5),
      offset="170,170", amt="2,1", spread="180,180", size="3,9", col=2, lyr=7)

def rubber(b):
    B(b, "rubber", random.choice(SINGLE), patt="burst", aim="world", amt="3,1",
      speed="10,6", spread="60,0", bounces="1,0.6", size="1.2,0.6", col=4, lyr=8)

def hug_wall(b):
    B(b, "hug", random.choice([ODD, EVEN]), rows="2", speed="7,7", size="2,1.7", lyr=6)

def spinflip(b, mag):
    E(b, "spin", random.choice([-1, 1]) * mag)

# ---------------------------------------------------------------- sections
def drop(start, end, intensity, final=False):
    impact(start)
    filters.append(dict(time=f(T(start)), filter="exposed", int="100", dur=f(P), fade=f"0,{f(P)}", lyr="10"))
    E(start, "bloom", 20, ease=False); E(start + 2, "bloom", 6)
    E(start, "chrom", 30, ease=False); E(start + 1, "chrom", 4)
    E(start, "time", 1, ease=False)
    flip = False
    for b in range(start, end):
        rel = b - start
        bar_beat = rel % 4
        kick(b, intensity)
        pulse(b, "size", 92 if not final else 86, 100, 0.45)
        if bar_beat in (1, 3):
            snare(b, intensity, flip); flip = not flip
        hat(b + 0.5, b)
        if intensity >= 2:
            hat(b + 0.75, b + 3)
        if rel % 4 == 0:
            spinflip(b, 3 + intensity * 1.5)
        if rel % 8 == 4:
            sweep(b, 4, rel % 16 == 4)
        if rel % 8 == 6:
            homing_volley(b)
        if rel % 16 == 14:
            laser(b, 2)
            E(b, "dist", random.choice([-25, 25]), ease=False); E(b + 2, "dist", 0)
        if intensity >= 3 and rel % 4 == 2:
            rubber(b + 0.25)
        if final and rel % 2 == 1:
            B(b + 0.5, "arrow", random.choice(SINGLE), patt="burst", amt="6,1",
              spread="40,0", speed="11,5", size="1,0.5", col=3, lyr=9)
        if rel % 16 == 0 and rel:
            E(b, "chrom", 15, ease=False); E(b + 1, "chrom", 4)
            E(b, "twist", random.choice([-2, 2])); E(b + 8, "twist", 0)
    E(end, "spin", 0); E(end, "twist", 0); E(end, "size", 100)

def brk(start, end):
    """bass-light bridge: offbeat arrows + slow spin + slowmo dips"""
    E(start, "spin", random.choice([-2, 2])); E(start, "bloom", 3)
    for b in range(start, end):
        if b % 2 == 0:
            B(b, "arrow", SINGLE[b % 8], amt="5,1", spread="100,0", speed="4,5", size="2,1", col=3, lyr=2)
        hat(b + 0.5, b)
        if (b - start) % 8 == 7:
            hug_wall(b)
    E(end - 4, "time", 0.5, ease=False); E(end - 2, "time", 1)
    # riser stream into the next drop
    B(end - 4, "plus", ALL, patt="stream", dur=f(4 * P - 0.05), rate="0.1", offset="0,180",
      speed="5,7", size="0.7,0.7", col=4, lyr=4)
    E(end - 4, "chrom", 0); E(end - 0.25, "chrom", 25, ease=False)

def quiet(start, end, step=4):
    for b in range(start, end, step):
        B(b, "bubble", SINGLE[(b // step) % 8], amt="3,1", spread="40,0", speed="3,5", size="2,2", col=2, lyr=1)

def build(start, end):
    n = end - start
    for i, b in enumerate(range(start, end)):
        dens = 1 + (4 * i) // n
        for k in range(dens):
            hat(b + k / dens, i + k)
        if i % 4 == 0:
            B(b, "ripple", ALL, offset="180,0", speed="4,5", pep="-1,5", size="3,3", col=4, lyr=6)
    E(start, "spot", 10, ease=False); E(end, "spot", 0)
    E(start, "size", 100); E(end - 0.5, "size", 120); E(end, "size", 100, ease=False)
    E(start, "spin", 0); E(end - 4, "spin", 6)

def chopped(start, end, hits, wild):
    """stuttering cut-up section: hits from the onset analysis"""
    E(start, "time", 1, ease=False)
    filters.append(dict(time=f(T(start)), filter="invert", int="100", dur=f((end - start) * P),
                        fade="0,0.5", lyr="10"))
    types = ["arrow", "plus", "homing", "ripple", "bubble", "rubber"]
    for n, h in enumerate(hits):
        b = start + h / 4
        typ = random.choice(types[: 4 + wild])
        kw = dict(amt=f"{random.randint(2, 5)},1", spread=f"{random.choice([20, 40, 90, 180])},0",
                  speed=f"{random.randint(5, 10)},5", size="1.3,1", col=random.randint(2, 4))
        if typ == "rubber":
            kw.update(bounces="1,0.6")
        if typ == "homing":
            kw.update(life="2.5")
        B(b, typ, random.choice(SINGLE + OPP + [ODD, EVEN]),
          patt=random.choice(["normal", "burst"]), lyr=1 + n % 3, **kw)
        if n % 3 == 0:
            E(b, "spin", random.choice([-12, -8, 8, 12]), ease=False)
            E(b + 0.25, "spin", 0)
        if n % 5 == 0:
            E(b, "chrom", random.choice([20, 35]), ease=False); E(b + 0.5, "chrom", 0)
    for b in range(start, end, 8):
        angles.append(dict(time=f(T(b)), angle=str(random.choice([-12, -6, 6, 12])), lyr="1"))
    angles.append(dict(time=f(T(end)), angle="0", lyr="1"))
    E(end, "spin", 0)

def onset_hits(a, b, pct=90):
    d = np.load("/tmp/claude-0/s/528286547960/scratchpad/feat.npz")
    t, on = d["t"], d["onset"]
    m = (t >= T(a)) & (t < T(b)); idx = np.where(m)[0]
    thr = np.percentile(on[m], pct)
    pk = [i for i in idx if on[i] > thr and on[i] == on[max(0, i - 4):i + 5].max()]
    return sorted(set(int(round((t[i] - FB) / (P / 4))) - a * 4 for i in pk))

# ---------------------------------------------------------------- song map (beats)
quiet(0, 16, 4)
E(0, "bloom", 3, ease=False); E(0, "size", 100, ease=False); E(0, "spin", 1)
build(16, 32)
drop(32, 96, 2)
brk(96, 112)
drop(112, 176, 3)
brk(176, 192)
drop(192, 222, 3)
clears.append(dict(time=f(T(222)), type="erase", super="True", lyr="1"))
E(222, "time", 0.35, ease=False); E(224, "time", 1, ease=False)
drop(224, 256, 3)
chopped(256, 284, onset_hits(256, 284), 0)
build(284, 320)
drop(320, 384, 4)
chopped(384, 448, onset_hits(384, 448), 2)
quiet(448, 496, 2)
E(448, "bloom", 0); E(448, "spot", 8); E(496, "spot", 0)
build(496, 512)
brk(512, 576)
drop(576, 640, 4, final=True)
domes.append(dict(time=f(T(608)), type="soft", size="30,30", dur=f(32 * P), place="radial", pos="0,0", lyr="2"))
# outro: thinning bubbles, fade out effects
quiet(640, 664, 4)
E(640, "spin", 0); E(640, "bloom", 0); E(640, "chrom", 0); E(640, "size", 100)

for name, b, col in [("Intro", 0, "40A4D8"), ("Build", 16, "33BEB8"), ("Drop 1", 32, "B2C225"),
                     ("Bridge", 96, "FECC2F"), ("Drop 2", 112, "F9A228"), ("Drop 3", 192, "F6621F"),
                     ("Cut-up", 256, "DB3838"), ("Drop 4", 320, "EE657A"), ("Chaos", 384, "A363D9"),
                     ("Calm", 448, "FFFFFF"), ("Groove", 512, "40A4D8"), ("Finale", 576, "DB3838")]:
    books.append(dict(time=f(T(b)), col=col, label=name, prac="True"))

# ---------------------------------------------------------------- write
def el(tag, a):
    return "  <%s %s />" % (tag, " ".join('%s="%s"' % (k, v) for k, v in a.items()))

colors = dict(bg1="1A1033", bg2="FF4F8B", outline="000000", floor="FFFFFF", score="FFFFFF",
              arrow="FFFFFF", arrow_2="FFD23F", arrow_3="FF4F8B", arrow_4="3FE0D0",
              homing="3FE0D0", homing_2="FFD23F", homing_3="FF4F8B", homing_4="B967FF",
              bubble="FF4F8B", bubble_2="FFD23F", bubble_3="3FE0D0", bubble_4="FFFFFF",
              hug="FFFFFF", hug_2="FF4F8B", hug_3="3FE0D0", hug_4="FFD23F",
              bigHug="FFFFFF", bigHug_2="FF4F8B", bigHug_3="3FE0D0", bigHug_4="FFD23F",
              plus="FFFFFF", plus_2="FFD23F", plus_3="FF4F8B", plus_4="3FE0D0",
              laser="FFFFFF", laser_2="FF4F8B", laser_3="3FE0D0", laser_4="FFD23F",
              ripple="FF4F8B", ripple_2="FFD23F", ripple_3="FFFFFF", ripple_4="3FE0D0",
              rubber="FFD23F", rubber_2="FF4F8B", rubber_3="3FE0D0", rubber_4="FFFFFF",
              floorA="21", scoreA="0", outA="100", solid="True")
settings = dict(by="Claude", en="8", enDisplay="classic", flare="beam", flareFit="True", diff="0",
                customDiff="CHAOS", notes="8 emitters, synced at 118.7 BPM. Low particles recommended.",
                bg="echo", hearts="True")

events.sort(key=lambda a: float(a["time"]))
bullets.sort(key=lambda a: float(a["time"]))
lines = ["<Song>", el("Info", dict(game="1.1.3", level="1")), el("Colors", colors), el("Settings", settings),
         el("Music", dict(preview="57", startAt="0", fadeIn="0", fadeOut="0", endAt=f(LENGTH)))]
lines += [el("Event", a) for a in events]
lines += [el("Bullet", a) for a in bullets]
lines += [el("Filter", a) for a in filters]
lines += [el("Clear", a) for a in clears]
lines += [el("Dome", a) for a in domes]
lines += [el("ArenaAngle", a) for a in angles]
lines.append(el("Editor", dict(grid="4", snap="True",
             layerNames="Kick|Snare|Hats|Sweeps|Homing|Impacts|Lasers|Rubber|Finale|FX|",
             extraLayers="Extra 1|Extra 2|Extra 3|Extra 4|Extra 5|Extra 6|Extra 7|Extra 8|Extra 9|Extra 10|")))
lines += [el("Bookmark", a) for a in books]
lines.append("</Song>")

os.makedirs(OUT, exist_ok=True)
open(os.path.join(OUT, "yamama.xml"), "w").write("\n".join(lines) + "\n")
open(os.path.join(OUT, "header.txt"), "w").write(
    f"title|Ya Mama\nartist|Fatboy Slim\nlength|{f(LENGTH)}\nbpm|118.7\nfirstBeat|{FB}")
shutil.copy("/root/.claude/uploads/3daeb7ea-bfc8-52c6-9973-79ffdf20b91b/20a625ad-Ya_Mama_-_Fatboy_Slim.ogg",
            os.path.join(OUT, "music.ogg"))
print("bullets", len(bullets), "events", len(events), "bullets/s %.1f" % (len(bullets) / LENGTH))
