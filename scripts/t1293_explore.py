#!/usr/bin/env python3
"""Exploratory, chosen after the checks: long-run binomial rates of the units whose draws differed."""
import bisect
import csv
import json
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1293_recount as R

TRIALS = 20000


def main():
    stored = {" ".join((r["finding"], r["reading"], r["unit"])): r
              for r in json.loads((R.OUT / "counts.json").read_text())}
    published, wanted = {}, []
    for line in (R.ROOT / "results/t743/t743.md").read_text().splitlines():
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) == 13 and cells[0].startswith("F") and cells[0][1].isdigit():
            published[" ".join(cells[:3])] = int(cells[7].split()[0]), int(cells[10])
    with open(R.OUT / "checks.csv", newline="") as f:
        for row in csv.DictReader(f):
            name, _, what = row["name"].partition(": ")
            if row["pass"] == "FAIL" and name in published and name not in wanted:
                wanted.append(name)
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["unit", "cut", "detected_rate", "completed_rate", "T743_detected_z", "T743_completed_z",
                     "recount_detected_z"])
    for key, unit, _ in R.units():
        name = " ".join(key)
        if name not in wanted:
            continue
        cut = stored[name]["cut"]
        rng = random.Random(f"t1293 explore {name}")
        cdf = R.binomial_cdf(unit.n, 1.37 * unit.E / unit.n)
        detected = completed = 0
        for _ in range(TRIALS):
            goal = min(unit.n, bisect.bisect_right(cdf, rng.random()))
            done, total = R.plant(unit, goal, rng)
            completed += done
            detected += done and total >= cut
        d, c = detected / TRIALS, completed / TRIALS

        def z(k, p):
            return f"{(k - 200 * p) / math.sqrt(200 * p * (1 - p)):+.1f}" if 0 < p < 1 else "-"

        writer.writerow([name, cut, f"{d:.4f}", f"{c:.4f}", z(published[name][0], d), z(published[name][1], c),
                         z(stored[name]["detected"], d)])


if __name__ == "__main__":
    main()
