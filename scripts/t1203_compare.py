"""T1203: compare the T600 replay with results/t600 and the F683 row.
Usage: python3 -I -B t1203_compare.py WORKTREE"""
import csv, filecmp, json, re, sys
from itertools import permutations
from pathlib import Path

root = Path(sys.argv[1])
old, new = root / "results/t600", root / "results/t1203/replay"
for f in ("controls.json", "controls.md", "controls.log"):
    print(f, "identical" if filecmp.cmp(old / f, new / f, shallow=False) else "DIFFERS")

# exact null of Spearman rho for 10 untied blocks: rho = (990 - 6S) / 990, S = sum of squared rank differences
num = [990 - 6 * sum((i - v) ** 2 for i, v in enumerate(p)) for p in permutations(range(10))]
n = len(num)
num.sort()
print("orders", n)
print("P(|rho|<.3)", sum(abs(x) < 297 for x in num) / n)
print("P(rho>=.6)", sum(x >= 594 for x in num) / n)
print("SD", (sum(x * x for x in num) / n) ** .5 / 990)
print("95th percentile", num[int(.95 * n) - 1] / 990)

j = json.loads((new / "controls.json").read_text())
print("shuffle share<.3", j["shuffle"]["share_abs_lt_.3"], "planted median", j["planted_line"]["median"])
print("counts", (new / "controls.log").read_text().splitlines()[0])
row = next(r for r in csv.reader(open(root / "findings.csv")) if r and r[0] == "F683")
print(" | ".join(row))
