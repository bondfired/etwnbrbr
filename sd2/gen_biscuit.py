"""Biscuit - Soundodger 2 level. 4 emitters, slow and floaty: "a biscuit's day".

Dough rises -> cracker holes -> chocolate-chip shelters -> oven -> cooling rack -> sugar shaker
-> dunk in tea -> crumble -> golden brown -> crumbs.

Sync: 136.05 BPM (felt as a 68 half-time groove), bar 0 at 1.6996 s.
  * drums (prefabs) sit on measured hit positions (hit-rate >= 60% across every 2-bar loop)
  * every strong melody note fires its own slow bullet; its brightness picks the emitter and aim
  * in the breakdown the bass line shrinks the arena step by step ("crumbling")
Only confirmed behaviour is used (EDITOR_NOTES.md). Needs biscuit_events.npz (audio analysis).
"""
import os, shutil
import numpy as np

BPM, DB0 = 136.05, 1.6996
SHIFT_MS = 50  # global timing shift; the offset test (section G) felt best at +50 ms in game
P = 60 / BPM
LENGTH = 302.6
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "[] Biscuit")
SONG = "/root/.claude/uploads/3daeb7ea-bfc8-52c6-9973-79ffdf20b91b/51c0765c-Biscuit.ogg"
EV = np.load(os.path.join(HERE, "biscuit_events.npz"))

def T(b): return DB0 + b * P
def B_of(t): return (t - DB0) / P
def f(x):
    s = ("%.3f" % x).rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s

# 4 emitters: 1 top, 2 right, 3 bottom, 4 left
ALL, PAIR_V, PAIR_H = "1-4", "1,3", "2,4"
EM = ["1", "2", "3", "4"]

LAYERS = ["Groove prefabs", "Kicks", "Snares", "Ghosts+sugar", "Melody drops", "Bass crumbs",
          "Cutter lasers", "Sprinkles+laser glow", "Ambient", "Hearts"]
(L_PREFAB, L_KICK, L_SNARE, L_GHOST, L_MEL, L_BASS, L_LASER, L_SPRINK, L_AMB, L_HEART) = range(1, 11)
EXTRAS = ["Filters", "Flash filters", "Text", "Cracker holes", "Chocolate chips", "Crumb domes",
          "Extra 7", "Extra 8", "Extra 9", "Extra 10"]
X_FILTER, X_FLASH, X_TEXT, X_ART, X_CHIP, X_CRUMB = range(1, 7)

# ------------------------------------------------------------------ event tracks
class Track:
    def __init__(self, name, base):
        self.name, self.base, self.cur, self.last, self.keys = name, base, base, -1e9, []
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
        if round(T(b), 3) < self.last: return
        self.snap(b, hit); self.to(b + back, self.base)

tr = {n: Track(n, v) for n, v in dict(time=1, spin=0, twist=0, size=100, dist=0, chrom=0, bloom=0,
                                       spot=0, blur=0, grav=0).items()}

bullets, masters, prefabs, filters, texts, arts, domes = [], [], [], [], [], [], []

def mk(typ, en, lyr, patt="normal", aim="center", **kw):
    a = dict(time="0", en=en, patt=patt, type=typ)
    if "col" in kw: a["col"] = str(kw.pop("col"))
    a["aim"] = aim
    for k in ("dur", "rate", "life", "rows", "offset", "amt", "speed", "spread", "pep", "size"):
        if k in kw: a[k] = str(kw.pop(k))
    a.update({k: str(v) for k, v in kw.items()})
    a["lyr"] = str(lyr)
    return a

def place(b, a):
    a = dict(a); a["time"] = f(T(b)); bullets.append(a)

def place_t(t, a):
    a = dict(a); a["time"] = f(t); bullets.append(a)

# ------------------------------------------------------------------ grooves (measured, 8-beat cycle)
# (beat, ms offset). Kick on 1 (+ pickup), snare on beat 2 of each bar, ghosts, hats before the snare.
KICK_A = [(0.083, -5), (0.417, 7), (4.083, -9), (4.417, 5)]
KICK_C = [(0.083, -2), (0.417, 8), (0.917, 25), (4.083, -11), (5.0, -15), (6.583, -13)]
SNARE = [(1.0, -10), (5.0, -10)]
GHOST = [(2.583, -9), (6.583, -8), (7.0, -3)]
HAT = [(0.917, 27), (4.917, 26)]

def at(p): return p[0] + p[1] / 1000 / P

def groove(kind):
    out = []
    kicks = KICK_C if kind == "C" else KICK_A
    for i, p in enumerate(kicks):
        main = p[0] in (0.083, 4.083)
        if main:      # big round biscuits rolling side by side (parallel pair)
            out.append((at(p), mk("bubble", PAIR_H if p[0] < 4 else PAIR_V, L_KICK, par="True",
                                  speed="3,3", size="2.2,2.2", col=2)))
        elif kind == "C":
            out.append((at(p), mk("arrow", EM[i % 4], L_KICK, amt="2,1", spread="24,0", speed="4,4",
                                  size="1,1", col=3)))
        else:
            out.append((at(p), mk("arrow", EM[(i + 1) % 4], L_KICK, speed="4,4", size="0.9,0.9", col=3)))
    for i, p in enumerate(SNARE):
        if kind == "C":
            out.append((at(p), mk("arrow", ALL, L_SNARE, rows="2", offset=f"{30 if i else -30},0",
                                  speed="4.5,4.5", size="1,1", col=2)))
        else:  # slow floating boomerangs from all four sides
            out.append((at(p), mk("plus", ALL, L_SNARE, offset=f"{35 if i else -35},0", speed="4,4",
                                  pep="3,3", size="1.1,1.1", col=2)))
    for i, p in enumerate(GHOST):
        out.append((at(p), mk("arrow", EM[(i * 3 + 2) % 4], L_GHOST, speed="4.5,4.5", size="0.7,0.7", col=4)))
    if kind in ("B", "C"):
        for i, p in enumerate(HAT):   # sugar: a soft random puff just before each snare
            out.append((at(p), mk("plus", EM[(i * 2 + 1) % 4], L_SPRINK, patt="burst", amt="3,1",
                                  spread="70,0", speed="2,4", pep="0,0", size="0.5,0.5", col=4)))
    return sorted(out, key=lambda x: x[0])

GROOVES = {1: groove("A"), 2: groove("B"), 3: groove("C")}
for gid, recipe in GROOVES.items():
    kids = []
    for rb, a in recipe:
        a = dict(a); a["time"] = f(rb * P); kids.append(a)
    masters.append((dict(ID=str(gid), dur=f(8 * P)), kids))

def use_groove(gid, b0, beats):
    assert beats % 8 == 0 and b0 % 8 == 0
    prefabs.append(dict(ID=str(gid), time=f(T(b0)), offset="0", totalDur=f(beats * P), lyr=str(L_PREFAB)))

# ------------------------------------------------------------------ melody & bass from the audio
def strong_notes(kind, a, z, pct=75, gap=0.75):
    t, s = EV[kind + "_t"], EV[kind + "_s"]
    b = B_of(t); m = (b >= a) & (b < z)
    if not m.any(): return []
    thr = np.percentile(s[m], pct)
    idx = [i for i in np.where(m)[0] if s[i] >= thr]
    out, last = [], -1e9
    for i in idx:
        if b[i] - last >= gap:
            out.append(i); last = b[i]
    return out

def melody_drops(a, z, pct=75, gap=0.75, paired=False, spd=3.2):
    """each strong melody note = one slow drop; brightness -> emitter + aim (the tune steers the shots)"""
    idx = strong_notes("mel", a, z, pct, gap)
    c = EV["mel_c"]
    lo, hi = np.percentile(c, 10), np.percentile(c, 90)
    for n, i in enumerate(idx):
        x = float(np.clip((c[i] - lo) / (hi - lo), 0, 1))       # 0 = dark/low, 1 = bright/high
        em = "3" if x < 0.33 else ("1" if x > 0.66 else ("2" if n % 2 else "4"))
        off = int(round((x - 0.5) * 60))
        if paired:
            em = {"1": "1,3", "3": "1,3", "2": "2,4", "4": "2,4"}[em]
        place_t(EV["mel_t"][i], mk("bubble", em, L_MEL, offset=f"{off},0", speed=f"{spd},{spd}",
                                   size="0.8,0.8", col=3 if x > 0.5 else 4))
    return len(idx)

# ------------------------------------------------------------------ visuals
def flt(b, name, beats, intensity=100, fin=0.0, fout=0.0):
    filters.append(dict(time=f(T(b)), filter=name, int=str(intensity), dur=f(beats * P),
                        fade=f"{f(fin)},{f(fout)}", lyr=str(X_FILTER if beats > 2 else X_FLASH)))

def text(b, txt, beats, sz="12,12", pos="0,0", col="FFF4E070", font="fredoka one none", fade=(1, 1)):
    texts.append(dict(time=f(T(b)), txt=txt, size=sz, dur=f(beats * P), pos=pos,
                      fade=f"{f(fade[0])},{f(fade[1])}", just="c", col=col, font=font,
                      purp="always_on", lyr=str(X_TEXT)))

def cracker_holes(a, z, alpha="14"):
    """faint docking holes behind the arena, like a cracker"""
    for k, (x, y) in enumerate((x, y) for y in (22, 0, -22) for x in (-22, 0, 22)):
        b = a + k * 0.25                                   # punched in one per 16th note
        arts.append(dict(time=f(T(b)), txt="•", size="14,14", dur=f((z - b) * P), pos=f"{x},{y}",
                             fade=f"{f(2 * P)},{f(2 * P)}", just="c", col="FFF4E0" + alpha,
                             font="fredoka one none", purp="always_on", lyr=str(X_ART)))

def chips(a, z, r=30, size=10):
    """chocolate chips: small HARD domes - they block bullets, so you can shelter behind them"""
    for k, (x, y) in enumerate(((r, r), (-r, r), (-r, -r), (r, -r))):
        b = a + k                                          # chips drop in one per beat
        domes.append(dict(time=f(T(b)), type="hard", size=f"{size},{size}", dur=f((z - b) * P),
                          place="coord", pos=f"{x},{y}", lyr=str(X_CHIP)))

def crumbs(b, x, y, beats=6):
    """a crumb: a small SOFT dome that falls with gravity"""
    domes.append(dict(time=f(T(b)), type="soft", size="7,5", dur=f(beats * P), place="coord",
                      pos=f"{x},{y}", oGrav="True", lyr=str(X_CRUMB)))

def cutter(b, beats=8, turn=45):
    """cookie cutter: four lasers through the middle, turning slowly (1 s warm-up before they hurt)"""
    place(b, mk("laser", ALL, L_LASER, patt="stream", dur=f(beats * P), offset=f"0,{turn}", col=2))
    glow = mk("laser", ALL, L_LASER, patt="stream", dur=f(beats * P), offset=f"0,{turn}", size="2.5,2.5",
              col=3, deco="True")
    glow["lyr"] = str(L_SPRINK)                            # harmless glow twin on its own row
    place(b, glow)

def heart(b, en="1"):
    place(b, mk("heart", en, L_HEART, aim="player", speed="3,3"))

def ambient(a, z, step=4, spd=2.5):
    for i, b in enumerate(range(a, z, step)):
        place(b, mk("bubble", EM[i % 4], L_AMB, speed=f"{spd},{spd}", size="1.5,1.5", col=2))

def breathe(a, z, hit=97):
    """gentle zoom on the kick of every bar"""
    for b in range(a, z, 4):
        tr["size"].pulse(b + 0.083, hit, 1)

def shimmer(a, z, amp=12):
    """oven heat: distortion sways every two beats"""
    tr["dist"].hold(a)
    for k, b in enumerate(range(a + 2, z + 1, 2)):
        tr["dist"].to(b, amp if k % 2 == 0 else -amp)
    tr["dist"].to(z + 1, 0)

# ------------------------------------------------------------------ the day (beats; bar = 4 beats)
# DOUGH b0-24 - near-silent opening: the arena rises like dough
tr["size"].snap(-3, 55); tr["size"].to(24, 100)
tr["spot"].snap(-3, 40); tr["spot"].to(24, 0)
tr["spin"].snap(-3, 0.3)
flt(-3, "pastel", 27, 60, 0, 4 * P)
text(2, "BISCUIT", 18, sz="18,18", fade=(2, 2))
ambient(0, 24, 4, 2.2)

# A1 b24-88 - the groove arrives; cracker holes; the melody steers every drop
use_groove(1, 24, 64)
cracker_holes(24, 88)
melody_drops(24, 88, pct=80, gap=1.0)
breathe(24, 88)
tr["bloom"].pulse(24, 10, 4)
tr["spin"].to(28, 0.6)

# T1 b88-104 - the cookie cutter
cutter(88, 8, 45); cutter(96, 8, -45)
melody_drops(88, 104, pct=70, gap=1.0)
tr["time"].snap(88, 0.8); tr["time"].hold(103); tr["time"].to(104, 1)
tr["spin"].to(90, 0)

# B1 b104-136 - chocolate chips appear: hard domes you can hide behind; sugar puffs
use_groove(2, 104, 32)
chips(104, 136)
breathe(104, 136)
tr["bloom"].pulse(104, 12, 4)
tr["spin"].to(108, -0.6)

# C1 b136-192 - the oven: heat shimmer, warm filter, fuller groove
use_groove(3, 136, 56)
flt(136, "honey", 56, 45, 2 * P, 2 * P)
shimmer(136, 190)
tr["bloom"].snap(136, 8); tr["bloom"].hold(190); tr["bloom"].to(192, 0)
for i, b in enumerate(range(136, 192, 16)):
    tr["spin"].to(b + 2, 1.2 if i % 2 == 0 else -1.2)
heart(150, "2")

# D1 b192-208 - cooling rack: slow motion, cool light
tr["time"].snap(192, 0.5); tr["time"].hold(206); tr["time"].to(208, 1)
tr["spin"].to(194, 0)
tr["blur"].snap(192, 3); tr["blur"].hold(206); tr["blur"].to(208, 0)
flt(192, "air", 16, 70, P, P)
ambient(192, 208, 2, 2.5)
melody_drops(192, 208, pct=70, gap=1.0)

# B2 b208-264 - the sugar shaker: everything drifts down with a little gravity
use_groove(2, 208, 56)
tr["grav"].snap(208, 0.6); tr["grav"].hold(262); tr["grav"].to(264, 0)
def nearest_hit(kind, b, window=0.5):
    """beat position of the strongest real hit of `kind` within +-window beats of b (or None)"""
    t, s = EV[kind + "_t"], EV[kind + "_s"]; bb = B_of(t)
    m = np.abs(bb - b) <= window
    return float(bb[m][np.argmax(s[m])]) if m.any() else None

for i, b in enumerate(range(208, 264, 4)):
    hb = nearest_hit("hat", b + 3.5)
    if hb is None: continue
    place(hb, mk("plus", "1", L_SPRINK, patt="burst", aim="world", offset="180,0", amt="6,1",
                      spread="120,0", speed="1.5,3.5", pep="0,0", size="0.5,0.5", col=4))
breathe(208, 264)
tr["spin"].to(210, 0.8)
tr["bloom"].pulse(208, 10, 4)

# C2 b264-296 - the dunk: tea-coloured light, the arena sinks and rises, one long slow-motion dip
use_groove(3, 264, 32)
flt(264, "moonlight", 32, 55, 2 * P, 2 * P)
tr["size"].hold(264); tr["size"].to(280, 82); tr["size"].hold(286); tr["size"].to(296, 100)
tr["time"].snap(286, 0.35); tr["time"].hold(290); tr["time"].to(292, 1)
tr["spot"].snap(286, 30); tr["spot"].hold(290); tr["spot"].to(292, 0)
tr["spin"].to(266, -1)
for b in range(264, 296, 8):
    place(b + at(SNARE[1]), mk("ripple", ALL, L_SNARE, offset="180,0", speed="3,3", pep="-1,5",
                                size="3,3", col=4))

# A2 b296-400 - the biscuit turns on its plate: twist = spin (bullets fly straight), then twist alone
use_groove(1, 296, 104)
cracker_holes(296, 400)
melody_drops(296, 400, pct=80, gap=1.0)
heart(298, "4")
tr["spin"].to(300, 1.5); tr["twist"].snap(300, 1.5); tr["twist"].hold(344)
tr["spin"].snap(344, 0); tr["twist"].hold(352); tr["twist"].to(360, -1); tr["twist"].hold(392)
tr["twist"].to(400, 0)
breathe(296, 400)
for b in (296, 328, 360):
    tr["bloom"].pulse(b, 10, 4)

# BRK b400-448 - the crumble: every bass note shrinks the arena, crumbs fall
flt(400, "bleak", 48, 60, 2 * P, 2 * P)
idx = strong_notes("bass", 400, 440, pct=60, gap=1.0)
tr["size"].hold(400)
steps = len(idx)
for n, i in enumerate(idx):
    b = B_of(EV["bass_t"][i])
    tr["size"].snap(b, round(100 - 30 * (n + 1) / steps, 1))
    place_t(EV["bass_t"][i], mk("arrow", "3" if n % 2 == 0 else "1", L_BASS, offset=f"{(n * 23) % 50 - 25},0",
                                speed="2.6,2.6", size="1.2,1.2", col=2))
tr["size"].hold(440); tr["size"].to(448, 100)
tr["grav"].snap(400, 1); tr["grav"].hold(440); tr["grav"].to(444, 0)
for n, b in enumerate(range(402, 440, 3)):
    crumbs(b, (n * 17) % 60 - 30, 60 if n % 2 == 0 else -60)
melody_drops(400, 448, pct=85, gap=2.0, spd=2.6)
tr["spot"].hold(440); tr["spot"].to(446, 35); tr["spot"].snap(448, 0)

# C3 b448-504 - golden brown: the fullest groove, a filter per 4 bars, the cutter returns
use_groove(3, 448, 56)
for i, b in enumerate(range(448, 504, 16)):
    flt(b, ["honey", "glare", "redder", "pastel"][i % 4], 16, 45, P, P)
    tr["spin"].to(b + 2, 1.5 if i % 2 == 0 else -1.5)
cutter(464, 8, 60); cutter(488, 8, -60)
shimmer(448, 502, 8)
tr["bloom"].snap(448, 14); tr["bloom"].to(452, 6); tr["bloom"].hold(500); tr["bloom"].to(504, 0)
heart(472, "1")

# A3 b504-616 - tea party: melody drops now come in pairs, the plate turns gently
use_groove(1, 504, 112)
cracker_holes(504, 616, alpha="1C")
melody_drops(504, 616, pct=80, gap=1.0, paired=True)
tr["spin"].to(508, 0.8); tr["spin"].hold(600); tr["spin"].to(616, 0)
breathe(504, 616)
for b in (504, 536, 568, 600):
    tr["bloom"].pulse(b, 10, 4)

# CRUMBS b616-666 - the melody alone, the arena slowly closes like the end of the day
melody_drops(616, 664, pct=70, gap=1.0, spd=2.6)
tr["size"].hold(616); tr["size"].to(660, 70)
tr["spot"].hold(616); tr["spot"].to(664, 45)
flt(640, "grayscale", 28, 100, 16 * P, 0)
text(648, "thanks for playing", 14, sz="8,8", font="fredoka one none", fade=(2, 2))
for t in tr.values():
    if t.last < T(668) - 1e-6 and t.cur != t.base:
        t.to(668, t.base)

books = [("Dough", 0, "F3D9A4"), ("Cracker", 24, "E8B86D"), ("Cookie cutter", 88, "C98B4A"),
         ("Chocolate chips", 104, "7A4A2A"), ("Oven", 136, "E8562A"), ("Cooling rack", 192, "9FD3E6"),
         ("Sugar shaker", 208, "FFFFFF"), ("Dunk", 264, "B5835A"), ("Plate", 296, "E8B86D"),
         ("Crumble", 400, "8A6F55"), ("Golden brown", 448, "F2A93B"), ("Tea party", 504, "E8B86D"),
         ("Crumbs", 616, "BFA98A")]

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

colors = dict(bg1="2A1A10", bg2="E8B86D", outline="2A1A10", floor="F3D9A4", score="FFF4E0",
              arrow="FFF4E0", arrow_2="E8B86D", arrow_3="7A4A2A", arrow_4="9FD3E6",
              homing="9FD3E6", homing_2="E8B86D", homing_3="7A4A2A", homing_4="FFF4E0",
              bubble="C98B4A", bubble_2="E8B86D", bubble_3="7A4A2A", bubble_4="9FD3E6",
              hug="FFF4E0", hug_2="E8B86D", hug_3="9FD3E6", hug_4="7A4A2A",
              bigHug="FFF4E0", bigHug_2="E8B86D", bigHug_3="9FD3E6", bigHug_4="7A4A2A",
              plus="FFF4E0", plus_2="E8B86D", plus_3="7A4A2A", plus_4="9FD3E6",
              laser="FFF4E0", laser_2="E8562A", laser_3="F2A93B", laser_4="9FD3E6",
              ripple="9FD3E6", ripple_2="E8B86D", ripple_3="FFF4E0", ripple_4="9FD3E6",
              rubber="E8B86D", rubber_2="7A4A2A", rubber_3="9FD3E6", rubber_4="FFF4E0",
              floorA="22", scoreA="0", outA="100", solid="True")
settings = dict(by="Claude", en="4", enDisplay="classic", flare="beam", flareFit="True", diff="0",
                customDiff="slow & sweet",
                notes="A biscuit's day in 4 emitters: dough, cracker, cookie cutter, chocolate chips (hide behind them), oven, cooling rack, sugar shaker, dunk, crumble, golden brown, tea party. Every melody note steers a shot.",
                bg="clouds", hearts="True")

def shift(items):
    for a in items:
        a["time"] = f(max(0.0, float(a["time"]) + SHIFT_MS / 1000))
if SHIFT_MS:
    shift(bullets); shift(filters); shift(texts); shift(arts); shift(domes); shift(prefabs)
    for t in tr.values(): shift(t.keys)
    books = [(n, b + SHIFT_MS / 1000 / P, c) for n, b, c in books]
bullets.sort(key=lambda a: float(a["time"]))
moved = unstack(bullets) + unstack(filters + texts + arts + domes)
events = sorted((k for t in tr.values() for k in t.keys), key=lambda a: float(a["time"]))
lines = ["<Song>", el("Info", dict(game="1.1.3", level="1")), el("Colors", colors), el("Settings", settings),
         el("Music", dict(preview="60", startAt="0", fadeIn="0", fadeOut="0", endAt=f(LENGTH)))]
lines += [el("Event", e) for e in events]
lines += [el("Bullet", a) for a in bullets]
for head, kids in masters:
    lines.append("  <PrefabMaster %s>" % " ".join('%s="%s"' % kv for kv in head.items()))
    lines += [el("Bullet", k, "    ") for k in kids]
    lines.append("  </PrefabMaster>")
lines += [el("Prefab", p) for p in prefabs]
lines += [el("Filter", x) for x in filters]
lines += [el("Dome", x) for x in domes]
lines += [el("Text", x) for x in arts + texts]
lines.append(el("Editor", dict(grid="4", snap="True", layerNames="|".join(LAYERS) + "|",
                               extraLayers="|".join(EXTRAS) + "|")))
lines += [el("Bookmark", dict(time=f(T(b)), col=c, label=n, prac="True")) for n, b, c in books]
lines.append("</Song>")

os.makedirs(OUT, exist_ok=True)
open(os.path.join(OUT, "biscuit.xml"), "w").write("\n".join(lines) + "\n")
open(os.path.join(OUT, "header.txt"), "w").write(
    f"title|Biscuit\nartist|Unknown\nlength|{f(LENGTH)}\nbpm|{BPM}\nfirstBeat|{f(DB0 + SHIFT_MS / 1000)}")
if not os.path.exists(os.path.join(OUT, "music.ogg")):
    shutil.copy(SONG, os.path.join(OUT, "music.ogg"))
print(f"loose bullets {len(bullets)}, prefab instances {len(prefabs)}, events {len(events)}, "
      f"filters {len(filters)}, domes {len(domes)}, texts {len(arts) + len(texts)}, moved {moved}")

from check_level import check   # refuse to ship a level with a format no working level has
_err, _ = check(OUT)
if _err:
    raise SystemExit("format check failed:\n  " + "\n  ".join(_err))
print("format check OK")
