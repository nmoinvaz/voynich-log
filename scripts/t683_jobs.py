"""T683: write a job file. Usage: t683_jobs.py STAGE   (a: controls' texts, b: the other cells, c: beside)"""
import sys
sys.path.insert(0, __import__("os").path.dirname(__file__))
from itertools import product
SEEDS = range(980, 985)
CELLS = [(o, w, v) for o in ("before", "after") for w in (0, 2) for v in (0, 1, 2)]
stage = sys.argv[1]
if stage == "a":
    rows = [f"{L} {o} 0 0 {s}" for L in "AB" for o in ("before", "after") for s in SEEDS]
    rows += [f"{L} {o} {w} {v} 980 plant" for L in "AB" for o, w, v in ((o, w, v) for o in ("before", "after") for w, v in ((0, 0), (0, 2), (2, 0)))]
elif stage == "b":
    rows = [f"{L} {o} {w} {v} {s}" for L in "AB" for o, w, v in CELLS if (w, v) != (0, 0) for s in SEEDS]
else:
    rows = [f"{L} {o}_w{w}_v{v} {s}" for L in "AB" for o, w, v in CELLS for s in SEEDS]
print("\n".join(rows))
