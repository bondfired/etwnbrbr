"""Biscuit offset test: the same drum hits fired at 8 different time shifts, one per labelled
section, so the player can say which one feels in time. The winner becomes a global shift
in gen_biscuit.py (SHIFT_MS)."""
import os, shutil

BPM, DB0 = 136.05, 1.6996
P = 60 / BPM
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "[] Biscuit - Offset Test")
SRC = os.path.join(HERE, "[] Biscuit", "music.ogg")
KICK = [(0.083, -5), (4.083, -9)]
SNARE = [(1.0, -10), (5.0, -10)]
BOOK_COLS = ["F3D9A4", "E8B86D", "C98B4A", "9FD3E6"]   # bookmarks need hex colours
SHIFTS = [-250, -200, -150, -100, -50, 0, 50, 100]   # ms; negative = bullets earlier
START, SEC = 24, 16                                    # A1 starts at beat 24, 2 grooves per test

def f(x):
    s = ("%.3f" % x).rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s
def T(b): return DB0 + b * P
def at(p): return p[0] + p[1] / 1000 / P
def el(tag, a): return "  <%s %s />" % (tag, " ".join('%s="%s"' % kv for kv in a.items()))

bullets, texts, books = [], [], []
for i, ms in enumerate(SHIFTS):
    b0 = START + i * SEC
    label = "0 ms (as shipped)" if ms == 0 else f"{ms:+d} ms ({'earlier' if ms < 0 else 'later'})"
    books.append(dict(time=f(T(b0) - 0.3), col=BOOK_COLS[i % 4], label=f"{chr(65 + i)}: {label}", prac="True"))
    texts.append(dict(time=f(T(b0)), txt=f"{chr(65 + i)}   {label}", size="7,7", dur=f(SEC * P - 0.2),
                      pos="0,-38", fade="0.2,0.2", just="c", col="FFF4E0C0", font="fredoka one none",
                      purp="always_on", lyr="1"))
    for cyc in range(0, SEC, 8):
        for p in KICK:
            bullets.append(dict(time=f(T(b0 + cyc + at(p)) + ms / 1000), en="3", patt="normal",
                                type="bubble", aim="center", speed="3,3", lyr="1"))
        for p in SNARE:
            bullets.append(dict(time=f(T(b0 + cyc + at(p)) + ms / 1000), en="1-4", patt="normal",
                                type="arrow", aim="center", speed="3,3", lyr="2"))

end = T(START + len(SHIFTS) * SEC) + 2
settings = dict(by="Claude", en="4", enDisplay="classic", flare="beam", flareFit="True", diff="0",
                customDiff="calibration", notes="Kick = bubble from the bottom, snare = arrows from all 4. "
                "Which lettered section feels most in time?", bg="clouds", hearts="False")
BISCUIT_XML = open(os.path.join(HERE, "[] Biscuit", "biscuit.xml")).read()
COLORS_LINE = next(l for l in BISCUIT_XML.splitlines() if l.strip().startswith("<Colors "))
lines = ["<Song>", el("Info", dict(game="1.1.3", level="1")), COLORS_LINE, el("Settings", settings),
         el("Music", dict(preview="20", startAt="0", fadeIn="0", fadeOut="2", endAt=f(end)))]
lines += [el("Bullet", a) for a in sorted(bullets, key=lambda a: float(a["time"]))]
lines += [el("Text", t) for t in texts]
def ten(names, stem): return "|".join(names + [f"{stem} {k}" for k in range(len(names) + 1, 11)]) + "|"
lines.append(el("Editor", dict(grid="4", snap="True", layerNames=ten(["Kicks", "Snares"], "Layer"),
                               extraLayers=ten(["Labels"], "Extra"))))
lines += [el("Bookmark", b) for b in books]
lines.append("</Song>")
os.makedirs(OUT, exist_ok=True)
open(os.path.join(OUT, "offsettest.xml"), "w").write("\n".join(lines) + "\n")
open(os.path.join(OUT, "header.txt"), "w").write(
    f"title|Biscuit Offset Test\nartist|Unknown\nlength|{f(end)}\nbpm|{BPM}\nfirstBeat|{f(DB0)}")
shutil.copy(SRC, os.path.join(OUT, "music.ogg"))
shutil.copy(os.path.join(HERE, "[] Biscuit", "thumb.png"), os.path.join(OUT, "thumb.png"))
print(len(bullets), "bullets, ends at", f(end))

from check_level import check   # refuse to ship a level with a format no working level has
_err, _ = check(OUT)
if _err:
    raise SystemExit("format check failed:\n  " + "\n  ".join(_err))
print("format check OK")
