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

LAYERS = ["Groove prefabs", "Kicks", "Snares", "Hats", "Rain+boil", "Pepper+grill", "Relay streams",
          "Lasers+homing", "The pot (centre)", "Hearts+hugs"]
(L_PREFAB, L_KICK, L_SNARE, L_HAT, L_RAIN, L_PEPPER, L_RELAY, L_LASER, L_AMB, L_HEART) = range(1, 11)
L_STREAM, L_HOMING = L_RELAY, L_LASER
EXTRAS = ["Filters", "Flash filters", "Text", "Spice-star art", "Arena tilt", "Ingredient 1", "Ingredient 2",
          "Ingredient 3", "Ingredient 4", "Extra 10"]
X_FILTER, X_FLASH, X_TEXT, X_ART, X_TILT, X_DOME = 1, 2, 3, 4, 5, 6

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

# --- groove recipes: measured from the song's own drums (percussive band onsets, hit-rate >= 78%
#     across every 2-bar loop). (beat within the 8-beat cycle, measured offset in ms). The beat is
#     heavily swung, so these are NOT straight 8ths - that is what made v1 feel out of sync.
KICKS = [(0.0, -1), (0.667, 7), (1.5, 2), (1.792, 7), (3.083, -11),
         (4.0, -28), (4.667, 7), (5.5, 5), (6.292, 25), (7.833, -3)]
SNARES = [(0.958, 24), (2.958, 30), (4.958, 22), (7.0, 5)]          # beats 2 and 4
HATS = [(0.417, 26), (1.167, 13), (2.5, 4), (3.458, 5), (4.417, 26), (6.5, 5), (7.458, 4)]
GHOST_SNARE = (1.958, 30)

def at(pos):
    beat, ms = pos
    return beat + ms / 1000 / P

def groove(kick="single", snare="quad", hats=False, pickup=True):
    out = []
    for k, pos in enumerate(KICKS):
        if not pickup and pos[0] == 7.833:
            continue
        e = str(KICK_ORDER[k % 8])
        big = pos[0] in (0.0, 1.5, 4.0, 5.5)                 # the loudest kicks get the biggest shots
        if kick == "fan" and big:
            out.append((at(pos), mk(0, "arrow", e, L_KICK, amt="3,1", spread="26,0",
                                     speed="9,9", size="1.1,1.1", col=2)))
        else:
            out.append((at(pos), mk(0, "arrow", e, L_KICK, speed="9,9" if big else "9.5,9.5",
                                     size="1.3,1.3" if big else "0.9,0.9", col=2 if big else 3)))
    for i, pos in enumerate(SNARES):
        if snare == "quad":
            out.append((at(pos), mk(0, "arrow", ODD if i % 2 else EVEN, L_SNARE, speed="8.5,8.5", size="1.3,1.3")))
        elif snare == "boomerang":
            out.append((at(pos), mk(0, "plus", ALL, L_SNARE, offset=f"{25 if i % 2 else -25},0",
                                     speed="9,9", pep="5,5", size="1.1,1.1", col=2)))
        elif snare == "ring":
            out.append((at(pos), mk(0, "arrow", ALL, L_SNARE, offset=f"{20 if i % 2 else -20},0",
                                     speed="9,9", size="1.2,1.2", col=3)))
    if snare == "ring":
        out.append((at(GHOST_SNARE), mk(0, "arrow", ODD, L_SNARE, speed="9,9", size="0.8,0.8", col=4)))
    if hats:
        for j, pos in enumerate(HATS):
            out.append((at(pos), mk(0, "arrow", OPP[j % 4], L_HAT, speed="9.5,9.5", size="0.7,0.7", col=4)))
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

# ------------------------------------------------------------------ signature mechanics
arts, angles = [], []

def section_fx(a, z, zoom=96, dist=-12, chrom=0, crank=0, shake=0):
    """per-beat drum effects in time order (one loop so anchors never go backwards):
    kick zoom on 1/3, snare squeeze on 2/4, optional grinder crank (spin kicks) and pepper shake"""
    for b in range(a, z):
        rel = b % 4
        if rel in (0, 2):
            tr["size"].pulse(b, zoom, 0.45)
            if crank:
                tr["spin"].snap(b, crank); tr["spin"].to(b + 0.3, 0)
        else:
            if shake and rel == 3 and (b // 4) % 2 == 1:
                for k in range(4):                       # the shaker: 16th-note jolts
                    tr["dist"].snap(b + k * 0.25, dist if k % 2 == 0 else -dist)
                tr["dist"].to(b + 1, 0)
            else:
                tr["dist"].pulse(b, dist, 0.5)
            if chrom: tr["chrom"].pulse(b, chrom, 0.5)

def backdrop(a, z, glyph="*", step=1, turn=12, size=150, alpha="16", col="FFB627"):
    """giant faint spice-star behind the arena, turning one notch per step"""
    for i, b in enumerate(range(a, z, step)):
        arts.append(dict(time=f(T(b)), txt=glyph, size=f"{size},{size}", dur=f(step * P + 0.02), pos="0,0",
                         fade="0,0", just="c", col=col + alpha, font="alfa slab one white",
                         purp="always_on", angle=str((i * turn) % 360), lyr=str(X_ART)))

def tilt(b, angle):
    angles.append(dict(time=f(T(b)), angle=str(angle), lyr=str(X_TILT)))

def pepper(b, i):
    """shaker: a random burst of small grains from one emitter"""
    place(b, mk(0, "arrow", str(KICK_ORDER[(i * 3 + 1) % 8]), L_PEPPER, patt="burst", amt="6,1",
                spread="50,0", speed="6,10", size="0.6,0.6", col=4))

def grill(b, i):
    """grill grate: a row of 9 from two opposite emitters, angled - lanes cross each other"""
    place(b, mk(0, "arrow", OPP[i % 4], L_PEPPER, rows="9", offset=f"{30 if i % 2 else -30},0",
                speed="8,8", size="0.9,0.9", col=3))

def relay(a, z, clockwise=True, beats=2):
    """stir the pot: each beat the next emitter round the ring takes over a sweeping stream"""
    for i, b in enumerate(range(a, z)):
        e = (i % 8) if clockwise else (-i % 8)
        lo, hi = (55, -55) if clockwise else (-55, 55)
        place(b, mk(0, "arrow", EM[e], L_RELAY, patt="stream", dur=f(beats * P), rate="0.1",
                    offset=f"{lo},{hi}", speed="8,8", size="0.8,0.8", col=2 + i % 3))

def rain(a, z, step=0.5):
    """spice rain: every emitter drops a grain straight down (world aim) - dodge between the columns"""
    for i, k in enumerate(range(int((z - a) / step))):
        b = a + k * step
        place(b, mk(0, "plus" if i % 4 == 3 else "arrow", ODD if i % 2 == 0 else EVEN, L_RAIN,
                    aim="world", offset="180,0", speed="7,7", size="0.8,0.8", pep="0,0",
                    col=2 if i % 2 else 4))

def boil(a, z):
    """bubbles swell as they rise from the bottom emitters (size grows over the stream)"""
    for i, b in enumerate(range(a, z, 4)):
        place(b + 0.5, mk(0, "bubble", "4,5,6" if i % 2 == 0 else "3,7", L_RAIN, patt="stream", aim="world",
                          dur=f(2 * P), rate="0.25", offset="-15,15", speed="3,4", size="0.5,2", col=2))

def knives(a, z):
    """sweeping lasers; the arena tilts away from each cut"""
    for i, b in enumerate(range(a, z, 8)):
        lo, hi = (50, -50) if i % 2 == 0 else (-50, 50)
        place(b - 1.5, mk(0, "laser", EM[(i * 3) % 8], L_LASER, patt="stream", dur=f(3.5 * P),
                          offset=f"{lo},{hi}", col=2))
        place(b - 1.5, mk(0, "laser", EM[(i * 3) % 8], L_LASER, patt="stream", dur=f(3.5 * P),
                          offset=f"{lo},{hi}", size="2.5,2.5", col=3, deco="True"))   # harmless glow twin
        tilt(b, 8 if i % 2 == 0 else -8)
    tilt(z, 0)

def stutter(b0, b1, step=0.25):
    """record-scratch: time snaps between 0 and 1 every 16th"""
    k = 0
    while b0 + k * step < b1 - 1e-9:
        tr["time"].snap(b0 + k * step, 0 if k % 2 == 0 else 1); k += 1
    tr["time"].snap(b1, 1)

def stop_freeze(b, frozen=1, rewind=1, speed=-1, blackout=False):
    tr["time"].snap(b, 0); tr["time"].hold(b + frozen)
    tr["time"].snap(b + frozen, speed); tr["time"].hold(b + frozen + rewind)
    tr["time"].snap(b + frozen + rewind, 1)
    if blackout:                                   # spotlight slams shut on each half beat
        for k in range(int((frozen + rewind) * 2)):
            tr["spot"].snap(b + k * 0.5, 90 if k % 2 == 0 else 30)
        tr["spot"].snap(b + frozen + rewind, 0)
    else:
        tr["spot"].snap(b, 40); tr["spot"].hold(b + frozen + rewind); tr["spot"].to(b + frozen + rewind + 0.5, 0)
    flt(b, "invert", frozen + rewind)
    flt(b + frozen + rewind, "exposed", 0.5, 100, 0, 0.5 * P)

domes = []

def steam(b, beats):
    """the pot: a slow spiral of little grains drifting out of the centre emitter"""
    place(b, mk(0, "plus", "0", L_AMB, patt="stream", dur=f(beats * P), rate="0.3", amt="2,1",
                speed="2.5,2.5", spread="0,720", pep="0.1,0.1", size="0.5,0.5", col=4))

def pot_ring(b, n=6, spd=3.5, col=2):
    """the pot bubbles over: a ring bursting out of the centre"""
    place(b, mk(0, "bubble", "0", L_AMB, amt=f"{n},1", spread="360,0", speed=f"{spd},{spd}",
                size="0.8,0.8", col=col))

def ingredients(b, beats, n=4, dist=50, size=10):
    """soft domes that orbit with the twist: you can't pass through them, bullets can"""
    for k in range(n):
        domes.append(dict(time=f(T(b)), type="soft", size=f"{size},{size}", dur=f(beats * P), place="radial",
                          pos=f"{dist},{k * 360 // n}", oTwist="True", lyr=str(X_DOME + k)))

# ------------------------------------------------------------------ song map (beats)
# INTRO b0-8 - the pot, lid on: greyscale, spotlight, the spice-star slowly turning
flt(-1, "grayscale", 9, 100, 0, 3 * P)
tr["spot"].snap(-1, 35); tr["spot"].to(8, 0)
backdrop(-1, 8, step=1, turn=6, alpha="10")
text(0, "ALL SPICE", 7, sz="16,16", fade=(1, 1))
ambient(0, 8, 2, 3)
steam(0, 7.5)

# VERSE 1 - grind, shake, grill, stir
phrase_hit(8); text(8, "grind", 2, sz="7,7", pos="0,-62", col="FFF3E070", font="noto none", fade=(0, 0.5))
use_groove(1, 8, 16)
section_fx(8, 24, crank=4)                                   # spin kicks forward on every kick, like a mill
backdrop(8, 24, step=2, turn=20, alpha="14")

phrase_hit(24); text(24, "shake", 2, sz="7,7", pos="0,-62", col="FFF3E070", font="noto none", fade=(0, 0.5))
use_groove(2, 24, 16)
for i, b in enumerate(range(24, 40, 4)):
    pepper(b + at(HATS[3]) % 4, i)            # lands on the hat at 3.46
section_fx(24, 40, shake=10)
backdrop(24, 40, step=1, turn=-15, alpha="14")

phrase_hit(40); text(40, "grill", 2, sz="7,7", pos="0,-62", col="FFF3E070", font="noto none", fade=(0, 0.5))
use_groove(1, 40, 16)
for i, b in enumerate(range(40, 56, 2)):
    grill(b + at(HATS[0]) % 4 if i % 2 == 0 else b + at(HATS[1]) % 4, i)   # hats at 0.42 / 1.17
for i, b in enumerate(range(40, 56, 8)):
    tilt(b, 6 if i % 2 == 0 else -6)
section_fx(40, 56)
flt(40, "honey", 16, 35, P, P)

phrase_hit(56); text(56, "stir", 2, sz="7,7", pos="0,-62", col="FFF3E070", font="noto none", fade=(0, 0.5))
tilt(56, 0)
use_groove(2, 56, 8); hand_groove(2, 56, 64, 67)
relay(56, 66, clockwise=True)
ingredients(56, 11)
tr["twist"].hold(56); tr["twist"].to(60, 3); tr["twist"].hold(66); tr["twist"].to(67, 0)
section_fx(56, 67)
backdrop(56, 67, step=1, turn=30, alpha="18")

# STOP 1 b67-69 - freeze, invert, scratch, rewind
stop_freeze(67, frozen=0.5, rewind=1)
stutter(68.5, 69)
text(67, "...", 2, sz="20,20", fade=(0, 0.3))

# VERSE 2 - spice rain, boil, knives, taste test
hand_groove(3, 64, 69, 72); heart(70, "3")
phrase_hit(72); text(72, "spice rain", 2, sz="7,7", pos="0,-62", col="FFF3E070", font="noto none", fade=(0, 0.5))
use_groove(5, 72, 16)
rain(72, 88)
tr["spin"].snap(72, 1.5); tr["spin"].hold(87.9); tr["spin"].snap(88, 0)  # columns slowly rotate round you
section_fx(72, 88)
backdrop(72, 88, glyph="*", step=1, turn=8, size=190, alpha="12")

phrase_hit(88); text(88, "boil", 2, sz="7,7", pos="0,-62", col="FFF3E070", font="noto none", fade=(0, 0.5))
use_groove(3, 88, 16)
boil(88, 104)
for b in range(90, 104, 4):
    pot_ring(b + at(SNARES[0]), n=6, spd=3)
flt(88, "redder", 16, 30, P, P)
tr["twist"].snap(88, 2); tr["twist"].hold(103.9); tr["twist"].snap(104, 0)
section_fx(88, 104)

phrase_hit(104); text(104, "knives", 2, sz="7,7", pos="0,-62", col="FFF3E070", font="noto none", fade=(0, 0.5))
use_groove(3, 104, 16)
knives(104, 120)
for i, b in enumerate(range(104, 120, 4)):
    tr["spin"].snap(b, -3 if i % 2 == 0 else 3)
section_fx(104, 120)

phrase_hit(120); text(120, "taste test - touch the hugs", 3, sz="7,7", pos="0,-62", col="FFF3E070",
                      font="noto none", fade=(0, 0.5))
use_groove(2, 120, 8); hand_groove(2, 120, 128, 131)
hugs(120, 130)
tr["spin"].snap(120, 0); tr["spin"].to(130, 6)
tr["chrom"].hold(120); tr["chrom"].to(131, 20)
section_fx(120, 131, zoom=94)

# STOP 2 b131-133 - arena slams small, spotlight strobes, fast rewind
tr["spin"].snap(131, 0); tr["chrom"].snap(131, 0)
tr["size"].snap(131, 70); tr["size"].hold(133); tr["size"].snap(133, 100)
stop_freeze(131, frozen=1, rewind=1, speed=-2, blackout=True)
text(131, "...", 2, sz="20,20", fade=(0, 0.3))

# VERSE 3 b133-163 - full flavour: filter changes every bar, rain accents, counter-stir
hand_groove(4, 128, 133, 136); heart(134, "7")
tr["chrom"].base = 6
phrase_hit(136, 16); text(136, "full flavour", 2, sz="7,7", pos="0,-62", col="FFF3E070",
                          font="noto none", fade=(0, 0.5))
use_groove(4, 136, 16)
for i, b in enumerate(range(136, 152, 4)):
    flt(b, ["redder", "honey", "glare", "poster"][i % 4], 4, 45)
    rain(b + 3, b + 4, step=0.25)                                   # a quick shower to end each bar
    if i % 2 == 0: pot_ring(b + at(HATS[2]), n=8, spd=4, col=3)
    tr["spin"].snap(b, 4 if i % 2 == 0 else -4)
section_fx(136, 152, zoom=92, dist=-18, chrom=14)
backdrop(136, 152, step=1, turn=-25, size=170, alpha="18")

phrase_hit(152, 16); use_groove(4, 152, 8); hand_groove(4, 152, 160, 163)
relay(152, 160, clockwise=False, beats=1.5)
homing_every(152, 163, step=4, at=2)
tr["spin"].snap(152, -3); tr["spin"].hold(159.9); tr["spin"].snap(160, 0)
section_fx(152, 160, zoom=92, dist=-18, chrom=14)
flt(152, "poster", 8, 50)
stutter(160, 161, step=0.25)
section_fx(161, 163, zoom=92, dist=-18, chrom=14)

# BREATHER b163-167 - slow motion, the arena breathes
tr["chrom"].base = 0; tr["chrom"].snap(163, 0)
tr["time"].snap(163, 0.5); tr["time"].hold(166.5); tr["time"].to(167, 1)
tr["size"].hold(163); tr["size"].to(165, 115); tr["size"].to(167, 100)
tr["blur"].snap(163, 5); tr["blur"].hold(166); tr["blur"].to(167, 0)
flt(163, "grayscale", 4, 80, 0.5 * P, 0.5 * P)
steam(163, 3.5); heart(164, "5")
backdrop(163, 167, step=1, turn=4, alpha="10")

# OUTRO b167-181 - cooling down
hand_groove(5, 160, 167, 168); use_groove(5, 168, 8); hand_groove(5, 168, 176, 180)
section_fx(167, 180, zoom=97, dist=-8)
tr["spin"].hold(167); tr["spin"].to(180, -1)
flt(176, "grayscale", 8, 100, 4 * P, 0)
backdrop(167, 181, step=2, turn=10, alpha="0C")
text(176, "thanks for playing", 6, sz="8,8", font="noto none", fade=(1, 1.5))
for t in tr.values():
    if t.last < T(181) - 1e-6 and t.cur != t.base:
        t.to(181, t.base)

books = [("Intro", 0, "40A4D8"), ("Grind", 8, "33BEB8"), ("Shake", 24, "B2C225"), ("Grill", 40, "FECC2F"),
         ("Stir", 56, "F9A228"), ("Stop", 67, "FFFFFF"), ("Spice rain", 72, "F6621F"), ("Boil", 88, "DB3838"),
         ("Knives", 104, "EE657A"), ("Taste test", 120, "A363D9"), ("Stop 2", 131, "FFFFFF"),
         ("Full flavour", 136, "DB3838"), ("Breather", 163, "40A4D8"), ("Outro", 167, "33BEB8")]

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
settings = dict(by="Claude", en="8", center="True", enDisplay="classic", flare="beam", flareFit="True", diff="3",
                notes="A kitchen in 8 steps: grind, shake, grill, stir, spice rain, boil, knives, taste test (touch the hugs!). 8 emitters on the song's own drum loop, 88.45 BPM. Hearts after each stop.",
                bg="tess", hearts="True")

bullets.sort(key=lambda a: float(a["time"]))
moved = unstack(bullets) + unstack(filters + texts + arts + angles + domes)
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
lines += [el("Dome", x) for x in domes]
lines += [el("ArenaAngle", x) for x in angles]
lines += [el("Text", x) for x in arts + texts]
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
