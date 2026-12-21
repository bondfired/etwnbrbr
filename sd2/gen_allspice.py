"""All Spice (MF DOOM) - Soundodger 2 level. 8 emitters.

Built only on confirmed behaviour (see EDITOR_NOTES.md):
  * main bullet speed 8-10 (playtest), single-bullet rings are fair at any offset
  * one idea per phrase, grooves are PREFABS (2-bar masters repeated per phrase)
  * effects are anchor tracks: straight lines between anchors, same-time pair = snap
  * every pattern kind on its own named layer, nothing stacked
  * no domes yet (behaviour still being tested)

Beat grid from the audio: 88.45 BPM, downbeat 0 at 0.720 s. Drum loop per bar (swung):
kick 0, 0.5, 1.5, 2 + pickup 3.83 | snare 1, 3 | hats on the early off-beats (x.46).
"""
import os, shutil

BPM, DB0 = 88.45, 0.720
P = 60 / BPM
LENGTH = 125.504
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "[] MF DOOM - All Spice")
SONG = "/root/.claude/uploads/3daeb7ea-bfc8-52c6-9973-79ffdf20b91b/ceb1cbd8-All_Spice_-_MF_DOOM.ogg"

def T(b): return DB0 + b * P
def f(x):
    s = ("%.3f" % x).rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s

ALL, ODD, EVEN = "1-8", "1,3,5,7", "2,4,6,8"
EM = [str(i) for i in range(1, 9)]
OPP = ["1,5", "2,6", "3,7", "4,8"]
KICK_ORDER = [1, 4, 7, 2, 5, 8, 3, 6]          # walks round the arena, never the same side twice

LAYERS = ["Groove prefabs", "Kicks", "Snares", "Hats", "Streams", "Homing", "Lasers",
          "Boomerangs", "Ambient", "Hearts+hugs"]
L_PREFAB, L_KICK, L_SNARE, L_HAT, L_STREAM, L_HOMING, L_LASER, L_BOOM, L_AMB, L_HEART = range(1, 11)
EXTRAS = ["Filters", "Flash filters", "Text"] + [f"Extra {i}" for i in range(4, 11)]
X_FILTER, X_FLASH, X_TEXT = 1, 2, 3

# ------------------------------------------------------------------ event tracks
class Track:
    def __init__(self, name, base):
        self.name, self.base, self.cur, self.last, self.keys = name, base, base, -1.0, []
    def _add(self, t, v):
        t = round(t, 3)
        if t < self.last - 1e-9:
            raise ValueError(f"{self.name}: anchor at {t} before {self.last}")
        if self.keys and t == self.last and v == self.cur:
            return
        self.keys.append(dict(type=self.name, time=f(t), val=f(v))); self.last, self.cur = t, v
    def hold(self, b): self._add(T(b), self.cur)
    def to(self, b, v): self._add(T(b), v)
    def snap(self, b, v): self._add(T(b), self.cur); self._add(T(b), v)
    def pulse(self, b, hit, back):
        """snap to hit, slide back to base over `back` beats"""
        if round(T(b), 3) < self.last: return
        self.snap(b, hit); self.to(b + back, self.base)

tr = {n: Track(n, v) for n, v in dict(time=1, spin=0, twist=0, size=100, dist=0, chrom=0, bloom=0,
                                       spot=0, blur=0, grav=0).items()}

# ------------------------------------------------------------------ bullets
bullets, masters, prefabs, filters, texts = [], [], [], [], []

def mk(rel_beat, typ, en, lyr, patt="normal", aim="center", **kw):
    a = dict(time=rel_beat, en=en, patt=patt, type=typ)
    if "col" in kw: a["col"] = str(kw.pop("col"))
    a["aim"] = aim
    for k in ("dur", "rate", "life", "rows", "offset", "amt", "speed", "spread", "pep", "size"):
        if k in kw: a[k] = str(kw.pop(k))
    a.update({k: str(v) for k, v in kw.items()})
    a["lyr"] = str(lyr)
    return a

def place(b, a):
    a = dict(a); a["time"] = f(T(b)); bullets.append(a)

# --- groove recipes: list of (beat within a 2-bar / 8-beat cycle, bullet) -------------
def groove(kick="single", snare="quad", hats=False, pickup=True):
    out, k = [], 0
    for bar in (0, 4):
        for kb in (0, 0.5, 1.5, 2):
            e = str(KICK_ORDER[k % 8]); k += 1
            if kick == "fan":
                out.append((bar + kb, mk(0, "arrow", e, L_KICK, amt="3,1", spread="26,0",
                                         speed="9,9", size="1.1,1.1", col=2)))
            else:
                out.append((bar + kb, mk(0, "arrow", e, L_KICK, speed="9,9", size="1.2,1.2", col=2)))
        if pickup:
            out.append((bar + 3 + 5 / 6, mk(0, "arrow", str(KICK_ORDER[(k + 3) % 8]), L_KICK,
                                            speed="10,10", size="0.9,0.9", col=3)))
        for i, sb in enumerate((1, 3)):
            n = bar // 2 + i
            if snare == "quad":
                out.append((bar + sb, mk(0, "arrow", ODD if n % 2 else EVEN, L_SNARE,
                                         speed="8.5,8.5", size="1.3,1.3")))
            elif snare == "boomerang":
                out.append((bar + sb, mk(0, "plus", ALL, L_SNARE, offset=f"{25 if n % 2 else -25},0",
                                         speed="9,9", pep="5,5", size="1.1,1.1", col=2)))
            elif snare == "ring":
                out.append((bar + sb, mk(0, "arrow", ALL, L_SNARE, offset=f"{20 if n % 2 else -20},0",
                                         speed="9,9", size="1.2,1.2", col=3)))
        if hats:
            for j, hb in enumerate((0.46, 1.46, 2.46, 3.46)):
                out.append((bar + hb, mk(0, "arrow", OPP[(bar + j) % 4], L_HAT, speed="9.5,9.5",
                                         size="0.7,0.7", col=4)))
    return sorted(out, key=lambda x: x[0])

GROOVES = {
    1: groove("single", "quad"),
    2: groove("single", "quad", hats=True),
    3: groove("single", "boomerang", hats=True),
    4: groove("fan", "ring", hats=True),
    5: groove("single", "quad", pickup=False),
}
for gid, recipe in GROOVES.items():
    kids = []
    for rb, a in recipe:
        a = dict(a); a["time"] = f(rb * P); kids.append(a)
    masters.append((dict(ID=str(gid), dur=f(8 * P)), kids))

def use_groove(gid, b0, beats):
    """a prefab instance: the 2-bar groove repeated from beat b0 for `beats` beats (multiple of 8)"""
    assert beats % 8 == 0
    prefabs.append(dict(ID=str(gid), time=f(T(b0)), offset="0", totalDur=f(beats * P), lyr=str(L_PREFAB)))

def hand_groove(gid, b0, from_b, to_b):
    """the same groove placed bullet by bullet, for bars that are cut short by a stop"""
    for rb, a in GROOVES[gid]:
        for cyc in range(-1, 3):
            b = b0 + cyc * 8 + rb
            if from_b <= b < to_b:
                place(b, a)

# --- phrase add-ons ------------------------------------------------------------
def walk_streams(a, z):
    for i, b in enumerate(range(a, z, 2)):
        lo, hi = (50, -50) if i % 2 == 0 else (-50, 50)
        place(b + 0.5, mk(0, "arrow", str(KICK_ORDER[(i * 3) % 8]), L_STREAM, patt="stream",
                          dur=f(1.5 * P), rate="0.09", offset=f"{lo},{hi}", speed="8,8", size="0.9,0.9", col=4))

def homing_every(a, z, step=8, at=3):
    for i, b in enumerate(range(a, z, step)):
        place(b + at, mk(0, "homing", random_em(i), L_HOMING, aim="player", life="1.5", speed="8,8",
                         size="1.2,1.2", col=2))

def random_em(i): return str(KICK_ORDER[(i * 5 + 2) % 8])

def lasers(a, z):
    """one sweeping laser per 2 bars, warm-up starts a beat early so it lands on the downbeat"""
    for i, b in enumerate(range(a, z, 8)):
        lo, hi = (45, -45) if i % 2 == 0 else (-45, 45)
        place(b - 1.5, mk(0, "laser", OPP[i % 4].split(",")[0], L_LASER, patt="stream",
                          dur=f(3.5 * P), offset=f"{lo},{hi}", col=2))

def hugs(a, z):
    for i, b in enumerate(range(a, z, 4)):
        place(b + 1.5, mk(0, "hug", OPP[i % 4], L_HEART, speed="5,5"))

def heart(b, en="1"):
    place(b, mk(0, "heart", en, L_HEART, aim="player", speed="4,4"))

def ambient(a, z, step=1, spd=3):
    for i, b in enumerate(range(a, z, step)):
        place(b, mk(0, "bubble", EM[(i * 3) % 8], L_AMB, speed=f"{spd},{spd}", size="1.5,1.5", col=2))

# ------------------------------------------------------------------ visuals
def flt(b, name, beats, intensity=100, fin=0.0, fout=0.0):
    filters.append(dict(time=f(T(b)), filter=name, int=str(intensity), dur=f(beats * P),
                        fade=f"{f(fin)},{f(fout)}", lyr=str(X_FILTER if beats > 2 else X_FLASH)))

def text(b, txt, beats, sz="12,12", pos="0,0", col="FFFFFF60", font="alfa slab one white", fade=(0.5, 0.5)):
    texts.append(dict(time=f(T(b)), txt=txt, size=sz, dur=f(beats * P), pos=pos,
                      fade=f"{f(fade[0])},{f(fade[1])}", just="c", col=col, font=font,
                      purp="always_on", lyr=str(X_TEXT)))

def drum_fx(a, z, zoom=96, dist=-12, chrom=0):
    """kick zoom on 1 and 3, snare squeeze on 2 and 4"""
    for b in range(a, z):
        rel = (b % 4)
        if rel in (0, 2):
            tr["size"].pulse(b, zoom, 0.45)
        else:
            tr["dist"].pulse(b, dist, 0.5)
            if chrom: tr["chrom"].pulse(b, chrom, 0.5)

def phrase_hit(b, bloom=12):
    tr["bloom"].pulse(b, bloom, 2)

def stop(b, beats_frozen=1, rewind=1):
    """the beat drops out: bullets freeze, then rewind, then the beat lands"""
    tr["time"].snap(b, 0); tr["time"].hold(b + beats_frozen)
    tr["time"].snap(b + beats_frozen, -1); tr["time"].hold(b + beats_frozen + rewind)
    tr["time"].snap(b + beats_frozen + rewind, 1)
    tr["spot"].snap(b, 40); tr["spot"].hold(b + beats_frozen + rewind); tr["spot"].to(b + beats_frozen + rewind + 0.5, 0)
    flt(b, "invert", beats_frozen + rewind)
    flt(b + beats_frozen + rewind, "exposed", 0.5, 100, 0, 0.5 * P)

# ------------------------------------------------------------------ song map (beats)
# Intro b0-8: the sample on its own
flt(-1, "grayscale", 9, 100, 0, 3 * P)
tr["spot"].snap(-1, 35); tr["spot"].to(8, 0)
tr["spin"].hold(0); tr["spin"].to(2, 1)
text(0, "ALL SPICE", 7, sz="16,16", fade=(1, 1))
ambient(0, 8, 1, 3)

# Verse 1 b8-67: learn the groove, then add one thing per phrase
phrase_hit(8)
use_groove(1, 8, 16)                    # P1 kicks + snares
drum_fx(8, 24)
use_groove(2, 24, 16); phrase_hit(24)   # P2 + hats
drum_fx(24, 40)
use_groove(2, 40, 16); phrase_hit(40)   # P3 + homing, ticking spin
homing_every(40, 56)
tr["spin"].hold(40)
for i, b in enumerate(range(40, 56, 4)):
    tr["spin"].snap(b, 2 if i % 2 == 0 else -2)
drum_fx(40, 56)
use_groove(2, 56, 8); phrase_hit(56)    # P4 + walking streams, spin winds up
hand_groove(2, 56, 64, 67)
walk_streams(56, 66)
tr["spin"].snap(56, 0); tr["spin"].to(66, 4)
drum_fx(56, 67)

# Stop 1 b67-69
tr["spin"].snap(67, 0)
stop(67)
text(67, "...", 2, sz="20,20", fade=(0, 0.3))

# Verse 2 b69-131: boomerang snares, twist
hand_groove(3, 64, 69, 72)
heart(70, "3")
phrase_hit(72); use_groove(3, 72, 16)                     # P1 spin 3 + twist 3: bullets fly straight
tr["spin"].snap(72, 3); tr["twist"].snap(72, 3)
drum_fx(72, 88)
phrase_hit(88); use_groove(3, 88, 16)                     # P2 twist alone: hurricane curves
tr["spin"].snap(88, 0); tr["twist"].hold(88)
flt(88, "bleak", 16, 50, P, P)
drum_fx(88, 104)
phrase_hit(104); use_groove(3, 104, 16)                   # P3 sweeping lasers, spin flips per bar
tr["twist"].snap(104, 0)
for i, b in enumerate(range(104, 120, 4)):
    tr["spin"].snap(b, -3 if i % 2 == 0 else 3)
lasers(104, 120)
drum_fx(104, 120)
phrase_hit(120); use_groove(3, 120, 8)                    # P4 build: hugs to touch, colour creeps up
hand_groove(3, 120, 128, 131)
hugs(120, 130)
tr["spin"].snap(120, 0); tr["spin"].to(130, 6)
tr["chrom"].hold(120); tr["chrom"].to(131, 20)
drum_fx(120, 131)

# Stop 2 b131-133
tr["spin"].snap(131, 0); tr["chrom"].snap(131, 0)
stop(131)
text(131, "...", 2, sz="20,20", fade=(0, 0.3))

# Verse 3 b133-163: everything, red filter
hand_groove(4, 128, 133, 136)
heart(134, "7")
flt(133, "redder", 30, 40, P, P)
tr["chrom"].base = 6
phrase_hit(136, 16); use_groove(4, 136, 16)
for i, b in enumerate(range(136, 160, 4)):
    tr["spin"].snap(b, 4 if i % 2 == 0 else -4)
drum_fx(136, 152, zoom=92, dist=-20, chrom=14)
phrase_hit(152, 16); use_groove(4, 152, 8)
hand_groove(4, 152, 160, 163)
homing_every(152, 163, step=4, at=2)
drum_fx(152, 163, zoom=92, dist=-20, chrom=14)
tr["spin"].snap(160, 0)

# Dip b163-167: slow motion breather
tr["chrom"].base = 0; tr["chrom"].snap(163, 0)
tr["time"].snap(163, 0.5); tr["time"].hold(166.5); tr["time"].to(167, 1)
tr["blur"].snap(163, 5); tr["blur"].hold(166); tr["blur"].to(167, 0)
flt(163, "grayscale", 4, 80, 0.5 * P, 0.5 * P)
ambient(163, 167, 1, 3)
heart(164, "5")

# Outro b167-181
hand_groove(5, 160, 167, 168)
use_groove(5, 168, 8)
hand_groove(5, 168, 176, 180)
drum_fx(167, 180, zoom=97, dist=-8)
tr["spin"].hold(167); tr["spin"].to(180, -1)
flt(176, "grayscale", 8, 100, 4 * P, 0)
text(176, "thanks for playing", 6, sz="8,8", font="noto none", fade=(1, 1.5))
for t in tr.values():
    if t.last < T(181) - 1e-6 and t.cur != t.base:
        t.to(181, t.base)

books = [("Intro", 0, "40A4D8"), ("Verse 1", 8, "33BEB8"), ("+ hats", 24, "B2C225"),
         ("+ homing", 40, "FECC2F"), ("+ streams", 56, "F9A228"), ("Stop", 67, "FFFFFF"),
         ("Verse 2", 72, "F6621F"), ("Hurricane", 88, "DB3838"), ("Lasers", 104, "EE657A"),
         ("Hugs", 120, "A363D9"), ("Stop 2", 131, "FFFFFF"), ("Verse 3", 136, "DB3838"),
         ("Breather", 163, "40A4D8"), ("Outro", 167, "33BEB8")]

# ------------------------------------------------------------------ write
def el(tag, a, ind="  "):
    esc = lambda v: str(v).replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;")
    return "%s<%s %s />" % (ind, tag, " ".join('%s="%s"' % (k, esc(v)) for k, v in a.items()))

def unstack(items, n=10):
    used, moved = set(), 0
    for a in items:
        want = int(a["lyr"])
        for d in [0] + [x for k in range(1, n) for x in (k, -k)]:
            l = want + d
            if 1 <= l <= n and (a["time"], l) not in used: break
        moved += l != want; a["lyr"] = str(l); used.add((a["time"], l))
    return moved

colors = dict(bg1="1C0B08", bg2="E8562A", outline="000000", floor="FFF3E0", score="FFFFFF",
              arrow="FFF3E0", arrow_2="FFB627", arrow_3="E8562A", arrow_4="7FD1B9",
              homing="7FD1B9", homing_2="FFB627", homing_3="E8562A", homing_4="FFF3E0",
              bubble="E8562A", bubble_2="FFB627", bubble_3="7FD1B9", bubble_4="FFF3E0",
              hug="FFF3E0", hug_2="FFB627", hug_3="7FD1B9", hug_4="E8562A",
              bigHug="FFF3E0", bigHug_2="FFB627", bigHug_3="7FD1B9", bigHug_4="E8562A",
              plus="FFF3E0", plus_2="FFB627", plus_3="E8562A", plus_4="7FD1B9",
              laser="FFF3E0", laser_2="E8562A", laser_3="FFB627", laser_4="7FD1B9",
              ripple="E8562A", ripple_2="FFB627", ripple_3="FFF3E0", ripple_4="7FD1B9",
              rubber="FFB627", rubber_2="E8562A", rubber_3="7FD1B9", rubber_4="FFF3E0",
              floorA="18", scoreA="0", outA="100", solid="True")
settings = dict(by="Claude", en="8", enDisplay="classic", flare="beam", flareFit="True", diff="3",
                notes="8 emitters, built on the song's own drum loop (88.45 BPM). Hearts after each stop.",
                bg="tess", hearts="True")

bullets.sort(key=lambda a: float(a["time"]))
moved = unstack(bullets) + unstack(filters + texts)
events = sorted((k for t in tr.values() for k in t.keys), key=lambda a: float(a["time"]))
lines = ["<Song>", el("Info", dict(game="1.1.3", level="1")), el("Colors", colors), el("Settings", settings),
         el("Music", dict(preview="24", startAt="0", fadeIn="0", fadeOut="0", endAt=f(LENGTH)))]
lines += [el("Event", e) for e in events]
lines += [el("Bullet", a) for a in bullets]
for head, kids in masters:
    lines.append("  <PrefabMaster %s>" % " ".join('%s="%s"' % kv for kv in head.items()))
    lines += [el("Bullet", k, "    ") for k in kids]
    lines.append("  </PrefabMaster>")
lines += [el("Prefab", p) for p in prefabs]
lines += [el("Filter", x) for x in filters]
lines += [el("Text", x) for x in texts]
lines.append(el("Editor", dict(grid="4", snap="True", layerNames="|".join(LAYERS) + "|",
                               extraLayers="|".join(EXTRAS) + "|")))
lines += [el("Bookmark", dict(time=f(T(b)), col=c, label=n, prac="True")) for n, b, c in books]
lines.append("</Song>")

os.makedirs(OUT, exist_ok=True)
open(os.path.join(OUT, "allspice.xml"), "w").write("\n".join(lines) + "\n")
open(os.path.join(OUT, "header.txt"), "w").write(
    f"title|All Spice\nartist|MF DOOM\nlength|{f(LENGTH)}\nbpm|{BPM}\nfirstBeat|{f(DB0)}")
if not os.path.exists(os.path.join(OUT, "music.ogg")):
    shutil.copy(SONG, os.path.join(OUT, "music.ogg"))
n_prefab = sum(len(GROOVES[int(p["ID"])]) * int(round(float(p["totalDur"]) / (8 * P))) for p in prefabs)
print(f"loose bullets {len(bullets)}, prefab masters {len(masters)}, prefab instances {len(prefabs)} "
      f"(~{n_prefab} bullets via prefabs), events {len(events)}, filters {len(filters)}, moved {moved}")
