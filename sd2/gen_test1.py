"""SD2 Test 1 - basics. One idea at a time, each labelled on screen.

Questions it answers (player reports back what they saw):
  A. What does the speed number feel like? (2 / 4 / 6 / 8 / 10)
  B. Normal pattern with speed "3,9" - is the 2nd number ignored?
  C. Stream with speed "2,10" - does speed ramp from start to end?
  D. Stream with offset "60,-60" - does the aim sweep?
  E. 8-emitter ring: offset 0 vs 30 vs 60 - which leaves gaps?
  F. amount + spread: amount 5, spread 20 vs 60 vs 180
  G. rows: rows 1 vs 4 vs 8
Uses the Ya Mama music (first ~75 s) only as a beat; the song itself is not the point.
"""
import os, shutil

BPM, FB = 118.7, 0.389
P = 60 / BPM
OUT = "/home/user/etwnbrbr/sd2/[] SD2 Test 1 - Basics"
MUSIC = "/home/user/etwnbrbr/sd2/[] Fatboy Slim - Ya Mama/music.ogg"

def T(b): return FB + b * P
def f(x):
    s = ("%.3f" % x).rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s

items = []

LAYER = [1]

def bullet(b, **a):
    d = dict(lyr=str(LAYER[0]), time=f(T(b)), en="1", patt="normal", type="arrow", aim="center")
    d.update({k: str(v) for k, v in a.items()})
    items.append(("Bullet", d))

def label(b, txt, beats):
    items.append(("Text", dict(time=f(T(b)), txt=txt, size="7,7", dur=f(beats * P), pos="0,62",
                               fade="0,0.2", just="c", col="FFFFFFFF", font="noto none",
                               purp="always_on", onTop="True", lyr="1")))

b = 2
LAYER[0] = 1
# A. speed ladder from emitter 1 (top)
for s in (2, 4, 6, 8, 10):
    label(b, f"A  speed {s}", 4)
    bullet(b, speed=f"{s},{s}", size="2,2")
    bullet(b + 2, speed=f"{s},{s}", size="2,2")
    b += 4
LAYER[0] = 2
# B. normal, speed 3,9
label(b, "B  normal, speed 3 then 9 (is 9 ignored?)", 6)
for k in range(3):
    bullet(b + 2 * k, speed="3,9", size="2,2")
b += 6
LAYER[0] = 3
# C. stream speed ramp
label(b, "C  stream, speed 2 to 10 over 4 beats", 6)
bullet(b, patt="stream", dur=f(4 * P), rate="0.15", speed="2,10", size="1.5,1.5")
b += 6
LAYER[0] = 4
# D. stream offset sweep
label(b, "D  stream, offset 60 to -60 (sweep)", 6)
bullet(b, patt="stream", dur=f(4 * P), rate="0.08", offset="60,-60", speed="5,5", size="1.5,1.5")
b += 6
LAYER[0] = 5
# E. 8-emitter rings with different offsets
for o in (0, 30, 60):
    label(b, f"E  all 8 emitters, offset {o}", 4)
    bullet(b, en="1-8", type="plus", offset=f"{o},0", speed="4,4", size="1.3,1.3")
    bullet(b + 2, en="1-8", type="plus", offset=f"{o},0", speed="4,4", size="1.3,1.3")
    b += 4
LAYER[0] = 6
# F. amount + spread
for sp in (20, 60, 180):
    label(b, f"F  amount 5, spread {sp}", 4)
    bullet(b, amt="5,1", spread=f"{sp},0", speed="4,4", size="1.5,1")
    bullet(b + 2, amt="5,1", spread=f"{sp},0", speed="4,4", size="1.5,1")
    b += 4
LAYER[0] = 7
# G. rows
for r in (1, 4, 8):
    label(b, f"G  rows {r}", 4)
    bullet(b, rows=str(r), speed="5,5", size="1.5,1")
    bullet(b + 2, rows=str(r), speed="5,5", size="1.5,1")
    b += 4
label(b, "done - tell Claude what you saw!", 6)
end = T(b + 6)

def el(tag, a):
    esc = lambda v: str(v).replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;")
    return "  <%s %s />" % (tag, " ".join('%s="%s"' % (k, esc(v)) for k, v in a.items()))

colors = dict(bg1="1A1033", bg2="3FE0D0", outline="000000", floor="FFFFFF", score="FFFFFF",
              arrow="FFD23F", homing="3FE0D0", bubble="FF4F8B", hug="FFFFFF", bigHug="FFFFFF",
              plus="FF4F8B", laser="FFFFFF", ripple="FF4F8B", rubber="FFD23F",
              floorA="21", scoreA="0", outA="100", solid="True")
settings = dict(by="Claude", en="8", enDisplay="classic", diff="0", customDiff="test",
                notes="Test level 1: watch each labelled section and report what you saw.", bg="none",
                hearts="True")
items.sort(key=lambda x: (x[0] != "Bullet", float(x[1]["time"])))
lines = ["<Song>", el("Info", dict(game="1.1.3", level="1")), el("Colors", colors), el("Settings", settings),
         el("Music", dict(preview="0", startAt="0", fadeIn="0", fadeOut="2", endAt=f(end)))]
lines += [el(t, a) for t, a in items]
lines.append(el("Editor", dict(grid="4", snap="True",
             layerNames="A speed|B normal 3-9|C stream speed|D stream sweep|E rings|F amount+spread|G rows|Layer 8|Layer 9|Layer 10|",
             extraLayers="Labels|Extra 2|Extra 3|Extra 4|Extra 5|Extra 6|Extra 7|Extra 8|Extra 9|Extra 10|")))
lines.append("</Song>")
os.makedirs(OUT, exist_ok=True)
open(os.path.join(OUT, "test1.xml"), "w").write("\n".join(lines) + "\n")
open(os.path.join(OUT, "header.txt"), "w").write(
    f"title|Test 1 - Basics\nartist|Fatboy Slim\nlength|{f(end)}\nbpm|118.7\nfirstBeat|{FB}")
shutil.copy(MUSIC, os.path.join(OUT, "music.ogg"))
shutil.copy(os.path.join(os.path.dirname(MUSIC), "thumb.png"), os.path.join(OUT, "thumb.png"))
print("sections end at %.1fs, bullets %d" % (end, sum(1 for t, _ in items if t == "Bullet")))
