"""Compare a T472 replay with its committed results. Usage: t1148_compare.py OLDDIR NEWDIR OUTDIR"""
import hashlib, json, sys
from pathlib import Path

old, new, out = map(Path, sys.argv[1:4])
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
lines, bad = [], 0
for name in ("control.jsonl", "control.log", "t472.md"):
    a, b = sha(old / name), sha(new / name); bad += a != b
    lines.append(f"{b}  {name}")
    print(name, "identical" if a == b else f"DIFFERS old {a} new {b}")
(out / "texts.sha256").write_text("\n".join(lines) + "\n")

load = lambda p: [json.loads(l) for l in open(p)]
A, B = load(old / "control.jsonl"), load(new / "control.jsonl")
key = lambda r: (r["kind"], r["n"], r["level"], r["layout"], r["rep"])
da, db = {key(r): r for r in A}, {key(r): r for r in B}
print("rows", len(A), len(B), "same keys", da.keys() == db.keys(), "rows equal", sum(da[k] == db.get(k) for k in da))

# counts behind F560 and Amendment 2, from the replayed rows
levels = ("line", "paragraph", "page")
def rate(n, lv, ly, arm, w):
    rs = [r for r in B if r["kind"] == "plant" and r["n"] == n and r["level"] == lv and r["layout"] == ly]
    return sum(r[arm]["role"][w][levels.index(lv)][n - 1] > 4 for r in rs) / len(rs)
cells = [(n, lv, ly) for n in (2, 3, 6, 13) for lv in levels for ly in "AB"]
for arm in ("oracle", "blind"):
    for w in ("zL", "zG"):
        print(arm, w, "cells at 100%:", sum(rate(*c, arm, w) == 1 for c in cells), "of", len(cells))
print("blind zG n 2-3 max:", max(rate(*c, "blind", "zG") for c in cells if c[0] < 4))
print("blind zG B max:", max(rate(*c, "blind", "zG") for c in cells if c[2] == "B"))
for n, ly in ((6, "A"), (6, "B"), (13, "A"), (13, "B")):
    print("blind zG line", n, ly, rate(n, "line", ly, "blind", "zG"))
print("blind zL line min:", min(rate(*c, "blind", "zL") for c in cells if c[1] == "line"))
neg = [r for r in B if r["kind"] == "naibbe" or (r["kind"] == "plant" and r["n"] == 1)]
for arm in ("oracle", "blind"):
    for w in ("zL", "zG"):
        for i, lv in enumerate(levels):
            for kind in ("naibbe", "plant"):
                rs = [r for r in neg if r["kind"] == kind]
                c = sum(max(r[arm]["role"][w][i][1:26]) > 4 for r in rs)
                if c: print("false alarm", arm, w, lv, kind, c, "of", len(rs))
print("files differing:", bad)
