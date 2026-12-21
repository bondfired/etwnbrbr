"""Format check for generated Soundodger 2 levels, from what every real level we have does.

Errors are things no working level does (and that can stop the game loading the level):
  * a base colour missing from <Colors> (every real level lists one for each bullet type)
  * colours that aren't hex (Bookmark/Text col, Colors values)
  * <Editor> layerNames / extraLayers without exactly 10 names each
  * a missing always-present attribute on Info/Settings/Music/Editor
  * elements out of the usual order, a Prefab pointing at no PrefabMaster, a negative or bad time
    on a top-level element

usage: python3 check_level.py "<level folder or xml>" [...]
"""
import os, re, sys, xml.etree.ElementTree as ET

REQUIRED = {
    "Info": ["game", "level"],
    "Colors": ["bg1", "bg2", "outline", "floor", "score", "arrow", "homing", "bubble", "hug", "bigHug",
               "plus", "laser", "ripple", "floorA", "scoreA"],
    "Settings": ["by", "en", "diff", "bg"],
    "Music": ["preview", "startAt", "fadeIn", "fadeOut", "endAt"],
    "Editor": ["snap", "layerNames", "extraLayers"],
}
HEAD = ["Info", "Colors", "Settings", "Unlock", "Music"]   # always first, in this order
BODY = ["Event", "Bullet", "PrefabMaster", "Prefab"]        # then these, in this order
TAIL = ["Editor", "Bookmark"]                               # always last
NOT_HEX = {"floorA", "scoreA", "outA", "solid", "glow"}
HEX = re.compile(r"^[0-9A-Fa-f]{6}([0-9A-Fa-f]{2})?$")


def check(path):
    if os.path.isdir(path):
        xs = [x for x in os.listdir(path) if x.endswith(".xml")]
        if len(xs) != 1:
            return [f"expected one .xml in the folder, found {xs}"], []
        if not os.path.basename(path.rstrip("/")).startswith("[] "):
            return ["folder name must start with '[] '"], []
        for need in ("header.txt",):
            if not os.path.exists(os.path.join(path, need)):
                return [f"missing {need}"], []
        path = os.path.join(path, xs[0])
    err, warn = [], []
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError as e:
        return [f"XML does not parse: {e}"], []
    if root.tag != "Song":
        err.append(f"root is <{root.tag}>, not <Song>")

    tags = [c.tag for c in root]
    for tag in ("Info", "Colors", "Settings", "Music", "Editor"):
        if tags.count(tag) != 1:
            err.append(f"<{tag}> appears {tags.count(tag)} times (needs exactly 1)")
    # order: head block, body block, free extras, tail block
    def rank(t):
        if t in HEAD: return HEAD.index(t)
        if t in BODY: return 10 + BODY.index(t)
        if t in TAIL: return 30 + TAIL.index(t)
        return 20
    ranks = [rank(t) for t in tags]
    for i in range(1, len(ranks)):
        if ranks[i] < ranks[i - 1]:
            err.append(f"<{tags[i]}> comes after <{tags[i - 1]}> (element {i}); real levels never do that")
            break

    for tag, keys in REQUIRED.items():
        for e in root.findall(tag):
            miss = [k for k in keys if k not in e.attrib]
            if miss:
                err.append(f"<{tag}> is missing {', '.join(miss)}")
    for e in root.findall("Colors"):
        for k, v in e.attrib.items():
            if k not in NOT_HEX and not HEX.match(v):
                err.append(f"<Colors {k}=\"{v}\"> is not a hex colour")
    for tag in ("Bookmark", "Text"):
        for e in root.findall(tag):
            if "col" in e.attrib and not HEX.match(e.get("col")):
                err.append(f"<{tag} time={e.get('time')} col=\"{e.get('col')}\"> is not a hex colour")
    for e in root.findall("Editor"):
        for k in ("layerNames", "extraLayers"):
            names = e.get(k, "").split("|")
            if names and names[-1] == "":
                names = names[:-1]
            if len(names) != 10:
                err.append(f"<Editor {k}> has {len(names)} names (needs 10, each ending in '|')")

    ids = {m.get("ID") for m in root.findall("PrefabMaster")}
    for p in root.findall("Prefab"):
        if p.get("ID") not in ids:
            err.append(f"<Prefab time={p.get('time')}> uses ID {p.get('ID')} with no PrefabMaster")
    for e in root:   # prefab children use relative times, which can be slightly negative
        if "time" in e.attrib:
            try:
                if float(e.get("time")) < 0:
                    err.append(f"<{e.tag}> has negative time {e.get('time')}")
            except ValueError:
                err.append(f"<{e.tag}> time is not a number: {e.get('time')}")
    return err, warn


if __name__ == "__main__":
    bad = 0
    for p in sys.argv[1:]:
        err, warn = check(p)
        name = os.path.basename(p.rstrip("/"))
        print(f"{'OK  ' if not err else 'FAIL'} {name}")
        for m in err: print("   error:", m)
        for m in warn: print("   warn: ", m)
        bad += bool(err)
    sys.exit(1 if bad else 0)
