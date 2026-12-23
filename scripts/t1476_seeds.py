"""T1476, after the results: the failing percentiles over 40 other seeds (exploratory).

Usage: t1476_seeds.py DL OUTDIR
"""
import collections
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import t1476_judge as j  # noqa: E402

CELLS = [("ZL", "j", "letS", "1.00"), ("IT", "x", "mark", "0.68")]
seen = {c: collections.Counter() for c in CELLS}
for seed in range(40):
    res = j.recount(j.REVIEWED, seed="t1476-sweep-%d" % seed)
    for cell in CELLS:
        name, g, key, _ = cell
        seen[cell]["%.2f" % res[name]["glyphs"][g]["control"][key]["pct"]] += 1
with open(j.OUT + "/seeds.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["cell", "T419", "percentile", "seeds_of_40"])
    for cell in CELLS:
        for value, n in sorted(seen[cell].items()):
            w.writerow(["%s %s %s" % cell[:3], cell[3], value, n])
