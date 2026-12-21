"""SD2 Test 2 - events, special bullets, prefab, domes. Each section is labelled on screen.

Uses the Ya Mama music only as a beat. Each section's bullets sit on their own named layer;
labels are on extra layer 1, domes on extra layer 2.
"""
import os, shutil

BPM, FB = 118.7, 0.389
P = 60 / BPM
OUT = "/home/user/etwnbrbr/sd2/[] SD2 Test 2 - Events"
MUSIC = "/home/user/etwnbrbr/sd2/[] Fatboy Slim - Ya Mama/music.ogg"

def T(b): return FB + b * P
def f(x):
    s = ("%.3f" % x).rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s

# ---------------------------------------------------------------- event tracks
class Track:
    """anchors: value moves in a straight line between anchors; same-time pair = snap"""
    def __init__(self, name, base):
        self.name, self.cur, self.last, self.keys = name, base, -1.0, []
    def _add(self, t, v):
        t = round(t, 3)
        assert t >= self.last - 1e-9, (self.name, t, self.last)
        if self.keys and t == self.last and v == self.cur:
            return                      # never two identical anchors on top of each other
        self.keys.append(dict(type=self.name, time=f(t), val=f(v))); self.last, self.cur = t, v
    def hold(self, b): self._add(T(b), self.cur)
    def to(self, b, v): self._add(T(b), v)
    def snap(self, b, v): self._add(T(b), self.cur); self._add(T(b), v)

tr = {n: Track(n, v) for n, v in dict(time=1, spin=0, twist=0, grav=0, size=100, dist=0, chrom=0,
                                       spot=0, blur=0).items()}

items, masters = [], []
LAYER = [1]

def bullet(b, **a):
    d = dict(time=f(T(b)), en="1", patt="normal", type="arrow", aim="center")
    d.update({k: str(v) for k, v in a.items()})
    d["lyr"] = str(LAYER[0])
    items.append(("Bullet", d))

def label(b, txt, beats):
    items.append(("Text", dict(time=f(T(b)), txt=txt, size="6,6", dur=f(beats * P), pos="0,62",
                               fade="0,0.2", just="c", col="FFFFFFFF", font="noto none",
                               purp="always_on", onTop="True", lyr="1")))

def dome(b, beats, typ, size, place, pos):
    items.append(("Dome", dict(time=f(T(b)), type=typ, size=size, dur=f(beats * P), place=place,
                               pos=pos, lyr="2")))

b = 2
# ---------------------------------------------------------------- A  time warp
LAYER[0] = 1
bullet(b, patt="stream", dur=f(11 * P), rate="0.15", speed="8,8", size="1.3,1.3")
label(b, "A  time warp: normal", 2)
tr["time"].hold(b + 2); label(b + 2, "A1  time 1 to 0 (bullets slow and freeze)", 4)
tr["time"].to(b + 4, 0); tr["time"].hold(b + 6)
label(b + 6, "A2  time -1 (bullets rewind)", 2); tr["time"].snap(b + 6, -1); tr["time"].hold(b + 8)
label(b + 8, "A3  snap to time 2 (fast)", 2); tr["time"].snap(b + 8, 2); tr["time"].hold(b + 10)
tr["time"].snap(b + 10, 1)
b += 14
# ---------------------------------------------------------------- B  spin
LAYER[0] = 2
for k in range(0, 12, 2):
    bullet(b + k, en="1-8", speed="8,8", size="1.2,1.2")
label(b, "B1  spin ramps 0 to 5", 4); tr["spin"].hold(b); tr["spin"].to(b + 4, 5)
label(b + 4, "B2  spin snaps to -5", 4); tr["spin"].snap(b + 4, -5); tr["spin"].hold(b + 8)
label(b + 8, "B3  ticking clock (snap 4 / 0 each beat)", 4)
for k in range(4):
    tr["spin"].snap(b + 8 + k, 4 if k % 2 == 0 else 0); tr["spin"].hold(b + 8 + k + 0.999)
tr["spin"].snap(b + 12, 0)
b += 14
# ---------------------------------------------------------------- C  twist / K obey-twist
LAYER[0] = 3
bullet(b, en="1,5", patt="stream", dur=f(8 * P), rate="0.12", speed="6,6", size="1.2,1.2")
label(b, "C1  twist 2 alone (bullets curve)", 4); tr["twist"].snap(b, 2); tr["twist"].hold(b + 4)
label(b + 4, "C2  twist 2 + spin 2 (should fly straight)", 4); tr["spin"].snap(b + 4, 2)
tr["spin"].hold(b + 8); tr["spin"].snap(b + 8, 0); tr["twist"].hold(b + 8)
b += 10
bullet(b, en="1", patt="stream", dur=f(6 * P), rate="0.12", speed="6,6", size="1.2,1.2", col="2")
LAYER[0] = 4
bullet(b, en="5", patt="stream", dur=f(6 * P), rate="0.12", speed="6,6", size="1.2,1.2", twst="False")
LAYER[0] = 3
label(b, "K  twist on: top stream obeys, bottom stream ignores it", 6)
tr["twist"].hold(b + 6); tr["twist"].snap(b + 6, 0)
b += 8
# ---------------------------------------------------------------- D  gravity
LAYER[0] = 4
for k in (0, 2, 4, 6):
    bullet(b + k, en="1-8", type="bubble", speed="4,4", size="1.2,1.2")
label(b, "D1  gravity +2 (which way do bullets fall?)", 4); tr["grav"].snap(b, 2); tr["grav"].hold(b + 4)
label(b + 4, "D2  gravity -2", 4); tr["grav"].snap(b + 4, -2); tr["grav"].hold(b + 8)
tr["grav"].snap(b + 8, 0)
b += 10
# ---------------------------------------------------------------- E  arena size
LAYER[0] = 5
for k in (0, 3, 6):
    bullet(b + k, en="1-8", speed="8,8")
label(b, "E1  arena shrinks to 60", 3); tr["size"].hold(b); tr["size"].to(b + 2, 60); tr["size"].hold(b + 3)
label(b + 3, "E2  arena grows to 140 (camera follows you?)", 4); tr["size"].to(b + 5, 140)
tr["size"].hold(b + 7); tr["size"].to(b + 9, 100)
b += 10
# ---------------------------------------------------------------- F  screen effects
LAYER[0] = 6
for k in range(0, 12, 2):
    bullet(b + k, en="1,5", speed="8,8")
for i, (name, val, txt) in enumerate([("dist", 50, "F1  distortion +50 (fisheye)"),
                                      ("dist", -50, "F2  distortion -50 (squeeze)"),
                                      ("chrom", 25, "F3  chromatic aberration 25"),
                                      ("spot", 50, "F4  spotlight 50"),
                                      ("blur", 10, "F5  blur 10")]):
    t0 = b + 2 * i
    label(t0, txt, 2); tr[name].snap(t0, val); tr[name].hold(t0 + 1.9); tr[name].to(t0 + 2, 0)
b += 12
# ---------------------------------------------------------------- G  hugs
LAYER[0] = 7
label(b, "G1  hugs: TOUCH them before they leave", 4)
bullet(b, en="1,5", type="hug", speed="4,4")
bullet(b + 2, en="3,7", type="hug", speed="4,4")
label(b + 5, "G2  big hug: stay inside to fill the meter (1.5 s)", 6)
bullet(b + 5, en="1", type="bigHug", life="1.5", speed="1.5,1.5")
b += 12
# ---------------------------------------------------------------- H  lasers
LAYER[0] = 8
label(b, "H1  laser: 1 s warm-up, then it sweeps 40 to -40", 5)
bullet(b, type="laser", patt="stream", dur=f(4 * P), offset="40,-40")
label(b + 6, "H2  4 lasers, spread 270, rotating", 6)
bullet(b + 6, type="laser", patt="stream", dur=f(5 * P), amt="4,1", spread="270,270", offset="0,90")
b += 14
# ---------------------------------------------------------------- I  plus boomerang
LAYER[0] = 9
for k, pep in enumerate((2, 5, 12)):
    label(b + 3 * k, f"I{k + 1}  plus, speed 9, pep {pep}", 3)
    bullet(b + 3 * k, type="plus", amt="3,1", spread="30,0", speed="9,9", pep=f"{pep},{pep}")
b += 11
# ---------------------------------------------------------------- J  size scaling / N heart
LAYER[0] = 10
label(b, "J1  amount 5, size 0.5 to 2 across the fan", 3)
bullet(b, amt="5,1", spread="60,0", speed="7,7", size="0.5,2")
label(b + 3, "J2  rows 5, size 2 to 0.5 front to back", 3)
bullet(b + 3, rows="5", speed="7,7", size="2,0.5")
b += 7
# ---------------------------------------------------------------- L  prefab
LAYER[0] = 1
label(b, "L  prefab: a 2-beat pattern repeated 4 times", 8)
masters.append((dict(ID="1", dur=f(2 * P)), [
    dict(time="0", en="1", patt="normal", type="arrow", aim="center", speed="8,8", lyr="1"),
    dict(time=f(P), en="5", patt="normal", type="arrow", aim="center", speed="8,8", lyr="1")]))
items.append(("Prefab", dict(ID="1", time=f(T(b)), offset="0", totalDur=f(8 * P), lyr="1")))
b += 10
# ---------------------------------------------------------------- M  domes
LAYER[0] = 2
label(b, "M1  hard dome in the middle, size 100 to 30 (trapped inside or pushed out?)", 5)
dome(b, 5, "hard", "100,30", "radial", "0,0")
b += 7
label(b, "M2  SOFT dome on the right: bullets pass, you can't", 5)
dome(b, 5, "soft", "30,30", "coord", "35,0")
bullet(b + 1, en="3", amt="5,1", spread="40,0", speed="6,6")
bullet(b + 3, en="3", amt="5,1", spread="40,0", speed="6,6")
b += 7
label(b, "M3  HARD dome on the right: blocks bullets too", 5)
dome(b, 5, "hard", "30,30", "coord", "35,0")
bullet(b + 1, en="3", amt="5,1", spread="40,0", speed="6,6")
bullet(b + 3, en="3", amt="5,1", spread="40,0", speed="6,6")
b += 7
LAYER[0] = 10
label(b, "N  heart: grab it for an extra hit", 4)
bullet(b, type="heart", aim="player", speed="4,4")
b += 5
label(b, "done - tell Claude what you saw!", 5)
end = T(b + 5)

# ---------------------------------------------------------------- write
def el(tag, a, indent="  "):
    esc = lambda v: str(v).replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;")
    return "%s<%s %s />" % (indent, tag, " ".join('%s="%s"' % (k, esc(v)) for k, v in a.items()))

colors = dict(bg1="1A1033", bg2="3FE0D0", outline="000000", floor="FFFFFF", score="FFFFFF",
              arrow="FFD23F", arrow_2="3FE0D0", homing="3FE0D0", bubble="FF4F8B", hug="FFFFFF",
              bigHug="FFFFFF", plus="FF4F8B", laser="FFFFFF", ripple="FF4F8B", rubber="FFD23F",
              floorA="21", scoreA="0", outA="100", solid="True")
settings = dict(by="Claude", en="8", enDisplay="classic", diff="0", customDiff="test",
                notes="Test level 2: events, special bullets, prefab, domes.", bg="none", hearts="True")
events = sorted((k for t in tr.values() for k in t.keys), key=lambda a: float(a["time"]))
items.sort(key=lambda x: float(x[1]["time"]))
order = ["Bullet", "PrefabMaster", "Prefab", "Dome", "Text"]
lines = ["<Song>", el("Info", dict(game="1.1.3", level="1")), el("Colors", colors), el("Settings", settings),
         el("Music", dict(preview="0", startAt="0", fadeIn="0", fadeOut="2", endAt=f(end)))]
lines += [el("Event", e) for e in events]
lines += [el("Bullet", a) for t, a in items if t == "Bullet"]
for head, kids in masters:
    lines.append("  <PrefabMaster %s>" % " ".join('%s="%s"' % kv for kv in head.items()))
    lines += [el("Bullet", k, "    ") for k in kids]
    lines.append("  </PrefabMaster>")
for tag in order[2:]:
    lines += [el(tag, a) for t, a in items if t == tag]
lines.append(el("Editor", dict(grid="4", snap="True",
    layerNames="A time + L prefab|B spin + M domes|C twist + K obeys|D gravity + K ignores|E arena size|"
               "F screen fx|G hugs|H lasers|I boomerang|J size + N heart|",
    extraLayers="Labels|Domes|Extra 3|Extra 4|Extra 5|Extra 6|Extra 7|Extra 8|Extra 9|Extra 10|")))
lines.append("</Song>")
os.makedirs(OUT, exist_ok=True)
open(os.path.join(OUT, "test2.xml"), "w").write("\n".join(lines) + "\n")
open(os.path.join(OUT, "header.txt"), "w").write(
    f"title|Test 2 - Events\nartist|Fatboy Slim\nlength|{f(end)}\nbpm|118.7\nfirstBeat|{FB}")
shutil.copy(MUSIC, os.path.join(OUT, "music.ogg"))
shutil.copy(os.path.join(os.path.dirname(MUSIC), "thumb.png"), os.path.join(OUT, "thumb.png"))
print("length %.1fs, bullets %d, events %d" % (end, sum(1 for t, _ in items if t == "Bullet"), len(events)))
