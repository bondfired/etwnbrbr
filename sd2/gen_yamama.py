"""Ya Mama (Fatboy Slim) - Soundodger 2 level, v2: playable chaos.

Design rules (learned from playtest + reference levels):
  * one main idea per phrase, accents on top; no stacked walls
  * 8-emitter shots are single bullets, usually offset so they spiral past centre
  * speeds 4-7 (refs median ~5); fast bullets only as sparse accents
  * breathing room every phrase; heart pickups after hard parts
  * effects are proper keyframe tracks (game interpolates between keyframes,
    two keyframes at the same time = instant step)
"""
import random, os, shutil
import numpy as np

random.seed(2026)
BPM, FB, LENGTH = 118.7, 0.389, 338.268
P = 60 / BPM
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = "/home/user/etwnbrbr/sd2/[] Fatboy Slim - Ya Mama"
SONG = "/root/.claude/uploads/3daeb7ea-bfc8-52c6-9973-79ffdf20b91b/20a625ad-Ya_Mama_-_Fatboy_Slim.ogg"

def T(b): return FB + b * P
def f(x):
    s = ("%.3f" % x).rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s

ALL, ODD, EVEN = "1-8", "1,3,5,7", "2,4,6,8"

# editor layers (organisation only - the game ignores them)
LAYERS = ["Kicks", "Kick fans", "Snares", "Hats", "Ghost hats", "Streams", "Lanes+bursts",
          "Spirals+rings", "Homing+rubber", "Hearts+hugs"]
(L_KICK, L_KICKFAN, L_SNARE, L_HAT, L_GHOST, L_STREAM, L_LANE, L_SPIRAL, L_HOMING, L_HEART) = range(1, 11)
EXTRAS = ["Filters", "Flash filters", "Countdowns", "Titles", "Domes", "Arena tilt", "Clears",
          "Extra 8", "Extra 9", "Extra 10"]
X_FILTER, X_FLASH, X_COUNT, X_TEXT, X_DOME, X_ANGLE, X_CLEAR = range(1, 8)
EM = [str(i) for i in range(1, 9)]
OPP = ["1,5", "2,6", "3,7", "4,8"]
QUAD = ["1,3,5,7", "2,4,6,8"]

bullets, filters, clears, domes, angles, texts, books = [], [], [], [], [], [], []

# ------------------------------------------------------------------ effect tracks
DROPPED = {}
class Track:
    def __init__(self, name, base):
        self.name, self.cur, self.base, self.last, self.keys = name, base, base, -1.0, []
    def _add(self, t, v, ease=None):
        t = round(t, 3)
        if t < self.last - 1e-6:
            DROPPED[self.name] = DROPPED.get(self.name, 0) + 1
            return False            # never write out-of-order keyframes
        k = dict(type=self.name, time=f(t), val=f(v))
        if ease == "out": k["out"] = "True"
        if ease == "in": k["in"] = "True"
        if ease == "both": k["in"] = k["out"] = "True"
        self.keys.append(k); self.last = t; self.cur = v
        return True
    def step(self, b, v):
        """instant jump at beat b"""
        t = round(T(b), 3)
        if t < self.last - 1e-6:
            DROPPED[self.name] = DROPPED.get(self.name, 0) + 1; return
        self._add(t, self.cur); self._add(t, v)
    def to(self, b, v, ease="out"):
        """glide from the previous keyframe to v at beat b"""
        self._add(T(b), v, ease)
    def hold(self, b):
        self._add(T(b), self.cur)
    def punch(self, b, hit, back, rest=None, ease="out"):
        """step to `hit`, glide back to rest over `back` beats"""
        if round(T(b), 3) < self.last - 1e-6:
            DROPPED[self.name] = DROPPED.get(self.name, 0) + 1; return
        self.step(b, hit); self.to(b + back, self.base if rest is None else rest, ease)

tr = {n: Track(n, v) for n, v in dict(spin=0, time=1, size=100, bloom=0, chrom=0, dist=0,
                                       twist=0, spot=0, grav=0, blur=0).items()}
spin, tme, size, bloom, chrom, dist, twist, spot, grav, blur = (tr[k] for k in
    ("spin", "time", "size", "bloom", "chrom", "dist", "twist", "spot", "grav", "blur"))

def base(track, v):
    track.base = v

# ------------------------------------------------------------------ bullet helpers
def B(b, typ, en, patt="normal", aim="center", lyr=1, col=None, **kw):
    a = dict(time=f(T(b)), en=en, patt=patt, type=typ)
    if col: a["col"] = str(col)
    a["aim"] = aim
    order = ("dur", "rate", "life", "rows", "offset", "amt", "speed", "spread", "pep", "bounces", "size")
    for k in order:
        if k in kw: a[k] = str(kw.pop(k))
    a.update({k: str(v) for k, v in kw.items()})
    a["lyr"] = str(lyr)
    bullets.append(a)

# reusable vocabulary ------------------------------------------------
def kick_pair(b, i, spd=5.5):
    """two big bubbles from opposite emitters (the 'par' idiom)"""
    B(b, "bubble", OPP[i % 4], par="True", speed=f"{spd},5", size="2.5,2.5", lyr=L_KICK)

def snare_spiral(b, i, spd=5, off=None, col=2, n=1):
    """plus from every emitter, offset so the ring spirals and leaves a gap"""
    o = off if off is not None else (60 if i % 2 else -60)
    extra = dict(amt=f"{n},1", spread="12,0") if n > 1 else {}
    B(b, "plus", ALL, offset=f"{o},0", speed=f"{spd},5", size="1.3,1.3", col=col, lyr=L_SNARE, **extra)

def snare_quad(b, i, spd=5.5):
    """four arrows, alternate sets - leaves 4 big gaps"""
    B(b, "arrow", QUAD[i % 2], amt="2,1", spread="14,0", speed=f"{spd},5", size="2,1", col=3, lyr=L_SNARE)

def hat(b, i, spd=6.5, lyr=None):
    B(b, "arrow", EM[(i * 3) % 8], speed=f"{spd},5", size="1,0.6", col=4, lyr=lyr or L_HAT)

def lane(b, i):
    """rows of arrows from opposite emitters, angled (Hampster idiom)"""
    B(b, "arrow", OPP[i % 4], rows="7", offset=f"{30 if i % 2 else -30},0", speed="5,5", col=2, lyr=L_LANE)

def walk_stream(b, i, beats=2, cw=True):
    """kalimba-style sweeping stream from one emitter"""
    a, z = (60, -60) if cw else (-60, 60)
    B(b, "arrow", EM[i % 8], patt="stream", dur=f(beats * P), rate="0.08", offset=f"{a},{z}",
      speed="5,5", col=2 + i % 3, lyr=L_STREAM)

def spiral_arm(b, rev=False):
    """all emitters, offset interpolated 0..180 -> pinwheel"""
    B(b, "plus", ALL, offset="180,0" if rev else "0,180", speed="4.5,4.5", size="1,1", col=3, lyr=L_SPIRAL)

def homing(b, en=None):
    B(b, "homing", en or random.choice(EM), aim="player", life="2.5", amt="2,1", spread="20,0",
      speed="5,5", size="2,1", col=2, lyr=L_HOMING)

def rubber(b):
    B(b, "rubber", random.choice(EM), patt="burst", aim="world", amt="2,1", speed="7,6",
      spread="40,0", bounces="1,0.6", size="1.2,0.8", col=4, lyr=L_HOMING)

def ripple_ring(b, col=4):
    B(b, "ripple", ALL, offset="180,0", speed="4,5", pep="-1,5", size="3,3", col=col, lyr=L_SPIRAL)

def heart(b, en="1"):
    B(b, "heart", en, aim="player", offset="-30,0", speed="4.5,5", lyr=L_HEART)

def bubble_drift(b, i, spd=3):
    B(b, "bubble", EM[i % 8], amt="3,1", spread="50,0", speed=f"{spd},5", size="2,2", col=2, lyr=L_LANE)

def hug_pair(b, i):
    B(b, "hug", QUAD[i % 2], rows="2", speed="4.5,4.5", size="2,1.7", lyr=L_HEART)

# ------------------------------------------------------------------ visual helpers
def flt(b, name, beats, intensity=100, fin=0.0, fout=0.0, lyr=None):
    lyr = lyr or (X_FILTER if beats > 2 else X_FLASH)
    filters.append(dict(time=f(T(b)), filter=name, int=str(intensity), dur=f(beats * P),
                        fade=f"{f(fin)},{f(fout)}", lyr=str(lyr)))

def text(b, txt, beats, sz="14,14", pos="0,0", col="FFFFFF70", font="alfa slab one white", fade=(0, 0.2)):
    texts.append(dict(time=f(T(b)), txt=txt, size=sz, dur=f(beats * P), pos=pos,
                      fade=f"{f(fade[0])},{f(fade[1])}", just="c", col=col, font=font,
                      purp="always_on", lyr=str(X_TEXT)))

def countdown(b):
    for k, w in enumerate(("3", "2", "1")):
        text(b + k, w, 0.9, sz="22,22", col="FFFFFF55", fade=(0, 0.3))
        texts[-1]["lyr"] = str(X_COUNT)

def freeze_release(b_freeze, b_release):
    """bullets hang in the air, then the drop lets them go"""
    tme.step(b_freeze, 0); tme.hold(b_release); tme.step(b_release, 1)

def rewind(b, beats=0.5, speed=-1):
    tme.step(b, speed); tme.hold(b + beats); tme.step(b + beats, 1)

def onset_hits(a, b, pct=88):
    d = np.load(os.path.join(HERE, "feat.npz"))
    t, on = d["t"], d["onset"]
    m = (t >= T(a)) & (t < T(b)); idx = np.where(m)[0]
    thr = np.percentile(on[m], pct)
    pk = [i for i in idx if on[i] > thr and on[i] == on[max(0, i - 4):i + 5].max()]
    return sorted(set(int(round((t[i] - FB) / (P / 4))) for i in pk))

# ------------------------------------------------------------------ sections
def intro(a, z):
    flt(a, "grayscale", z - a, 100, 0, 6 * P)
    spot.step(a, 15); spot.to(a + 14, 0, "in")
    base(bloom, 3); bloom.step(a, 3)
    spin.step(a, 1)
    text(a + 1, "YA MAMA", 6, sz="16,16", col="FFFFFF60", fade=(1, 1))
    text(a + 7, "8 emitters - keep moving", 6, sz="6,6", pos="0,-18", col="FFFFFF50",
         font="noto none", fade=(0.5, 1))
    for k, b in enumerate(range(a, z, 2)):
        bubble_drift(b, k)

def build(a, z, final_freeze=True):
    n = z - a
    for i, b in enumerate(range(a, z)):
        every = 2 if i < n / 2 else 1
        if i % every == 0:
            walk_stream(b, i, beats=1.5, cw=(i // 4) % 2 == 0)
        if i % 4 == 0:
            ripple_ring(b)
        if i >= n - 4:
            hat(b + 0.5, i)
    # tension: zoom in, chroma creeps up, spotlight pulses in the last bar
    size.hold(a); size.to(z - 0.5, 88, "in")
    chrom.hold(a); chrom.to(z - 0.5, 18, "in")
    spin.to(a + 1, 0); spin.to(z - 1, 6, "in")
    for k in range(4):
        spot.step(z - 4 + k, 8); spot.to(z - 4 + k + 0.6, 0)
    countdown(z - 3)
    if final_freeze:
        freeze_release(z - 0.5, z)

def drop_hit(b, filt="exposed"):
    flt(b, filt, 1, 100, 0, P)
    bloom.punch(b, 20, 2)
    chrom.step(b, 30); chrom.to(b + 1, chrom.base)
    size.step(b, 112); size.to(b + 1, 100)
    spin.step(b, 0)
    ripple_ring(b, col=2)

def accents(b, acc, inbar, bar):
    if acc == 0 and inbar == 3 and bar % 2 == 0:
        B(b + 0.5, "bubble", OPP[bar % 4], patt="burst", amt="4,1", spread="120,0", speed="4,1.5",
          size="1.6,1", col=3, lyr=L_LANE)
    if acc == 1 and inbar == 0 and bar % 2 == 1:
        lane(b + 0.5, bar)
    if acc == 2 and inbar == 0:
        walk_stream(b + 0.25, bar, beats=2, cw=bar % 2 == 0)
    if acc == 3 and inbar == 2 and bar % 2 == 0:
        spiral_arm(b + 0.5, rev=bar % 4 == 0)

def groove(a, z, lvl, flavour):
    """the main drop engine. lvl 1..4, flavour picks the phrase accents"""
    drop_hit(a)
    base(bloom, 5 + lvl); base(chrom, 3 + lvl)
    bloom.to(a + 2, bloom.base); chrom.hold(a + 1)
    spd = 5 + 0.3 * lvl
    for i, b in enumerate(range(a, z)):
        rel = b - a
        phrase, inbar = rel // 16, rel % 4
        bar = rel // 4
        last_bar = rel % 16 >= 12
        # --- skeleton
        if inbar in (0, 2):
            kick_pair(b, bar * 2 + inbar // 2, spd)
            if lvl >= 2:
                B(b, "arrow", OPP[(bar * 2 + inbar // 2 + 2) % 4], amt="3,1", spread="24,0",
                  speed=f"{spd + 0.5},5", size="1.5,0.8", col=3, lyr=L_KICKFAN)
            size.punch(b, 95 - lvl, 0.45)
        if inbar in (1, 3):
            if flavour == "quad" or (flavour == "mix" and phrase % 2):
                snare_quad(b, i, spd)
            else:
                snare_spiral(b, i, spd, n=1 if lvl < 3 else 2)
            dist.punch(b, random.choice([-18, 18]) - lvl * 2, 0.5)
        hat(b + 0.5, i, 6 + 0.25 * lvl)
        if lvl >= 2 and inbar in (1, 3):
            hat(b + 0.25, i + 2, 6, lyr=L_GHOST)
        if lvl >= 3 and inbar in (0, 2):
            hat(b + 0.75, i + 5, 6.5, lyr=L_GHOST)
        # --- per-phrase accents
        acc0 = (phrase + {"spiral": 0, "lanes": 1, "streams": 2, "mix": 3, "quad": 1}[flavour]) % 4
        for acc in ([acc0] if lvl < 3 else [acc0, (acc0 + 2) % 4]):
            accents(b, acc, inbar, bar)
        if lvl >= 2 and inbar == 2 and bar % 4 == 3:
            homing(b + 0.75)
        if lvl >= 3 and inbar == 1 and bar % 4 == 1:
            rubber(b + 0.5)
        if lvl >= 4 and inbar == 3 and not last_bar:
            hat(b + 0.75, i + 4, 7, lyr=L_GHOST)
        # --- motion
        if inbar == 0:
            d = 1 if bar % 2 == 0 else -1
            spin.to(b + 0.5, d * (2 + lvl), "both")
        # --- phrase seams
        if rel % 16 == 0 and rel:
            bloom.punch(b, 14, 1.5); chrom.punch(b, 18, 1)
        if rel % 16 == 14:
            # fill: bullets rewind for half a beat, screen twists
            rewind(b + 0.5, 0.5, -1)
            twist.step(b, random.choice([-2, 2])); twist.to(b + 2, 0)
    spin.to(z, 0)
    base(bloom, 3); base(chrom, 0); bloom.to(z, 3); chrom.to(z, 0)

def bridge(a, z, gravity=1.0, filt="bleak"):
    flt(a, filt, z - a, 60, P, P)
    grav.step(a, gravity); grav.hold(z - 4); grav.to(z - 2, 0)
    spin.to(a + 2, 2 if gravity > 0 else -2)
    for i, b in enumerate(range(a, z - 4)):
        B(b, "arrow", EM[(i * 5) % 8], amt="3,1", spread="60,0", speed="4,5", size="2,1", col=3, lyr=L_SNARE)
        if i % 4 == 1:
            spiral_arm(b + 0.5, rev=i % 8 == 1)
        if i % 4 == 3:
            hug_pair(b + 0.5, i)
        hat(b + 0.5, i, 5)
    # riser: one gentle spiral stream from all emitters, slow-mo dip, freeze, release
    B(z - 4, "plus", ODD, patt="stream", dur=f(3.5 * P), rate="0.3", offset="0,90",
      speed="4,5", size="0.8,0.8", col=4, lyr=L_STREAM)
    tme.step(z - 4, 0.6); tme.hold(z - 1)
    for k in range(4):
        spot.step(z - 4 + k, 6); spot.to(z - 4 + k + 0.5, 0)
    countdown(z - 3)
    freeze_release(z - 0.5, z)

def chopped(a, z, wild, filt):
    hits = [h for h in onset_hits(a, z) if a * 4 <= h < z * 4]
    flt(a, filt, z - a, 70, 0.3, 0.3)
    last = -99
    for n, h in enumerate(hits):
        if h - last < (1 if wild else 2):   # wild: 16ths allowed
            continue
        last = h
        b = h / 4
        r = random.random()
        if r < 0.45:
            B(b, "arrow", random.choice(EM), amt=f"{random.randint(2, 4)},1", spread="30,0",
              speed=f"{random.uniform(4.5, 6.5):.1f},5", size="1.5,0.8", col=random.randint(2, 4), lyr=L_KICK)
        elif r < 0.7:
            B(b, "plus", random.choice(OPP), speed="5,5", size="1.2,1.2", col=random.randint(2, 4), lyr=L_SNARE)
        elif r < 0.85:
            B(b, "bubble", random.choice(EM), patt="burst", amt="3,1", spread="90,0", speed="3.5,1.5",
              size="2,1", col=2, lyr=L_LANE)
        elif wild and r < 0.93:
            homing(b)
        else:
            ripple_ring(b, col=random.randint(2, 4))
        # visual stutter on every kept hit
        if n % 2 == 0:
            spin.punch(b, random.choice([-14, -9, 9, 14]), 0.25, 0)
        if n % 3 == 0:
            chrom.punch(b, random.choice([20, 35]), 0.4, 0)
        if wild and n % 7 == 0:
            flt(b, random.choice(["shift_right", "shift_behind", "invert"]), 0.25, 100)
    # undercurrent: a slow pinwheel every bar and an off-beat pair, so the cut-up never goes empty
    for k, b in enumerate(range(a, z)):
        if k % 4 == 0:
            spiral_arm(b, rev=k % 8 == 0)
        if k % 2 == 1:
            B(b + 0.5, "plus", OPP[k % 4], speed="4.5,5", size="1,1", col=4, lyr=L_HAT)
    for b in range(a, z, 8):
        angles.append(dict(time=f(T(b)), angle=str(random.choice([-14, -8, 8, 14])), lyr=str(X_ANGLE)))
    angles.append(dict(time=f(T(z)), angle="0", lyr=str(X_ANGLE)))
    if wild:
        # stuttering time: bullets lurch on the cut-up's bar lines
        for b in range(a + 8, z - 4, 8):
            tme.step(b, 0.4); tme.hold(b + 0.5); tme.step(b + 0.5, 1)
        # half-arena blocks: dodge to the other side (kalimba idiom)
        sides = ["0,45", "0,-45", "45,0", "-45,0"]
        for k, b in enumerate(range(a + 4, z - 4, 16)):
            domes.append(dict(time=f(T(b)), type="hard", size="100,100", dur=f(3 * P), place="coord",
                              pos=sides[k % 4], lyr=str(X_DOME)))
    spin.to(z, 0)

def calm(a, z):
    flt(a, "grayscale", z - a, 80, 2 * P, 2 * P)
    blur.step(a, 5); blur.hold(z - 4); blur.to(z, 0)
    base(bloom, 0); bloom.to(a + 2, 0)
    spin.to(a + 2, 1)
    spot.to(a + 2, 6); spot.hold(z - 8); spot.to(z - 4, 0)
    # four little pillars drift in pairs - weave between them
    pillars = [("-30,0", "30,0"), ("0,30", "0,-30"), ("-25,25", "25,-25"), ("25,25", "-25,-25")]
    for k, b in enumerate(range(a, z - 8, 12)):
        for pos in pillars[k % 4]:
            domes.append(dict(time=f(T(b)), type="hard", size="10,10", dur=f(10 * P), place="coord",
                              pos=pos, lyr=str(X_DOME)))
    for k, b in enumerate(range(a, z, 2)):
        bubble_drift(b, k, 2.8)
        if k % 6 == 5:
            hug_pair(b + 1, k)

def finale_extras(a, z):
    flt(a, "redder", 16, 40, P, P); flt(a + 16, "glare", 16, 50, P, P)
    flt(a + 32, "honey", 16, 40, P, P); flt(a + 48, "poster", 16, 50, P, P)
    for b in range(a + 8, z - 4, 16):
        angles.append(dict(time=f(T(b)), angle=str(random.choice([-10, 10])), lyr=str(X_ANGLE)))
        angles.append(dict(time=f(T(b + 8)), angle="0", lyr=str(X_ANGLE)))

def outro(a, z):
    for k, b in enumerate(range(a, z, 4)):
        bubble_drift(b, k, 2.5)
    for t in (bloom, chrom, size, spin, dist, twist):
        t.to(a + 4, t.base if t is not spin else 0)
    bloom.to(z, 0)
    flt(z - 8, "grayscale", 12, 100, 6 * P, 0)
    text(z - 6, "thanks for playing", 8, sz="8,8", col="FFFFFF60", font="noto none", fade=(1, 2))

# ------------------------------------------------------------------ song map (beats)
intro(0, 16)
build(16, 32)
groove(32, 96, 2, "spiral")
bridge(96, 112, 1.0, "bleak")
groove(112, 176, 2, "lanes")
heart(144, "3")
bridge(176, 192, -1.0, "maritime")
groove(192, 222, 3, "streams")
# the stop: music cuts out -> freeze everything, invert, rewind, wipe
flt(222, "invert", 2, 100)
tme.step(222, 0); tme.hold(223); tme.step(223, -2); tme.hold(223.75); tme.step(223.75, 0)
tme.hold(224); tme.step(224, 1)
clears.append(dict(time=f(T(223.75)), type="erase", super="True", lyr=str(X_CLEAR)))
text(222.25, "WAIT", 1.5, sz="20,20", col="FFFFFF80")
groove(224, 256, 3, "mix")
heart(256, "5")
chopped(256, 284, False, "poster")
build(284, 320)
groove(320, 384, 3, "quad")
heart(352, "7")
chopped(384, 448, True, "grayscale_invert")
heart(448, "1")
calm(448, 496)
build(496, 512)
groove(512, 576, 2, "streams")
# 512-576 is the mid-energy groove; finale gets the full kit
finale_extras(576, 640)
groove(576, 640, 4, "mix")
outro(640, 668)

for name, b, col in [("Intro", 0, "40A4D8"), ("Build", 16, "33BEB8"), ("Drop 1", 32, "B2C225"),
                     ("Bridge", 96, "FECC2F"), ("Drop 2", 112, "F9A228"), ("Bridge 2", 176, "FECC2F"),
                     ("Drop 3", 192, "F6621F"), ("The Stop", 222, "FFFFFF"), ("Cut-up", 256, "DB3838"),
                     ("Build 2", 284, "33BEB8"), ("Drop 4", 320, "EE657A"), ("Chaos", 384, "A363D9"),
                     ("Calm", 448, "FFFFFF"), ("Groove", 512, "40A4D8"), ("Finale", 576, "DB3838")]:
    books.append(dict(time=f(T(b)), col=col, label=name, prac="True"))

# ------------------------------------------------------------------ write
def el(tag, a):
    esc = lambda v: str(v).replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;")
    return "  <%s %s />" % (tag, " ".join('%s="%s"' % (k, esc(v)) for k, v in a.items()))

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
                customDiff="CHAOS (fair)",
                notes="v2 - reworked to be playable. 8 emitters, 118.7 BPM. Hearts drop after the hard parts. Low particles recommended.",
                bg="echo", hearts="True")

def unstack(items, n=10):
    """never put two items at the same time on the same layer: move to the nearest free layer"""
    used, moved = set(), 0
    for a in items:
        want = int(a["lyr"])
        for d in [0] + [x for k in range(1, n) for x in (k, -k)]:
            l = want + d
            if 1 <= l <= n and (a["time"], l) not in used:
                break
        moved += l != want
        a["lyr"] = str(l); used.add((a["time"], l))
    return moved

events = [k for t in tr.values() for k in t.keys]
events.sort(key=lambda a: float(a["time"]))      # stable: same-time step pairs keep their order
bullets.sort(key=lambda a: float(a["time"]))
print("moved off stacked layers:", unstack(bullets), "bullets,", unstack(filters + texts + domes + angles + clears), "extras")
lines = ["<Song>", el("Info", dict(game="1.1.3", level="2")), el("Colors", colors), el("Settings", settings),
         el("Music", dict(preview="57", startAt="0", fadeIn="0", fadeOut="0", endAt=f(LENGTH)))]
for tag, items in (("Event", events), ("Bullet", bullets), ("Filter", filters), ("Clear", clears),
                   ("Dome", domes), ("ArenaAngle", angles), ("Text", texts)):
    lines += [el(tag, a) for a in items]
lines.append(el("Editor", dict(grid="4", snap="True",
             layerNames="|".join(LAYERS) + "|", extraLayers="|".join(EXTRAS) + "|")))
lines += [el("Bookmark", a) for a in books]
lines.append("</Song>")

os.makedirs(OUT, exist_ok=True)
for old in os.listdir(OUT):
    if old.endswith(".xml"): os.remove(os.path.join(OUT, old))
open(os.path.join(OUT, "yamama.xml"), "w").write("\n".join(lines) + "\n")
open(os.path.join(OUT, "header.txt"), "w").write(
    f"title|Ya Mama\nartist|Fatboy Slim\nlength|{f(LENGTH)}\nbpm|118.7\nfirstBeat|{FB}")
if not os.path.exists(os.path.join(OUT, "music.ogg")):
    shutil.copy(SONG, os.path.join(OUT, "music.ogg"))
print("dropped keyframes", DROPPED)
print("bullets", len(bullets), "events", len(events), "filters", len(filters), "domes", len(domes),
      "texts", len(texts))
