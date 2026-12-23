"""Numbers that results/t638/README.md states and no T638 output prints.
Usage: t1164_check.py REPO BIBLES WORK DL"""
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vx
import t638_marks as m

repo = Path(sys.argv[1])
vx.setup(repo, sys.argv[4])

# quick count over every P locus of ZL, rosettes included, a bench around a rare gallows not counted
n = {True: [0, 0, 0], False: [0, 0, 0]}
for raw in open(repo / "voynich_20261028/data/ZL3b-n.txt", encoding="utf-8"):
    if h := re.match(r"<([^.>]+)\.\d+,.P\w?>\s*(.*)", raw):
        glyphs = m.units(h[2])[0]
        row = n["<%>" in h[2]]
        row[0] += 1
        if glyphs and glyphs[0] in m.GAL:
            bench = re.match(r"\{?c@", re.sub(r"<[^>]*>", "", h[2])) is not None
            row[1] += not bench
            row[2] += bench
for mark, (loci, gal, bench) in n.items():
    print("marked" if mark else "unmarked", "loci", loci, "gallows", gal, "rare benches", bench)

texts = {k: m.Text(m.parse(repo / "voynich_20261028/data" / f)) for k, f in m.FILES.items()}
a, b = ({r["key"] for r in t.rows if r["mark"]} for t in texts.values())
print("marks in ZL", len(a), "IT2a", len(b), "both", len(a & b))

gap = []
judge = m.judge


def recording(c, interval=True):
    r = judge(c, interval)
    if r["call"] != "undefined":
        gap.append(abs(r["p"] - r["p_exact"]))
    return r


m.judge = recording
from contextlib import redirect_stdout
from io import StringIO
with redirect_stdout(StringIO()):
    m.score(texts, Path(sys.argv[4]))
    m.posthoc(texts, Path(sys.argv[4]))
print("score and posthoc tests", len(gap), "largest |p - exact|", round(max(gap), 4))
