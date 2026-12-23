#!/usr/bin/env python3
"""Exploratory, after the results: planted detection rates in Currier A. Usage: IVTFF_DIR OUT_CSV"""
import csv, random, sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t1297_recount import CATS, CODE, GALLOWS, READINGS, Section, permuted, read_pages, tails

TRIALS = 50   # batches of 20

def main():
    ivtff, dest = Path(sys.argv[1]), Path(sys.argv[2])
    rows = []
    for reading in READINGS:
        sec = Section([p for p in read_pages(ivtff / f"{reading}-n.txt", CODE) if p[1] == "A"])
        E = sec.exact("page", GALLOWS, GALLOWS)
        rng = random.Random(f"t1297|{reading}|explore")
        found = {c: Counter() for c in CATS}
        for _ in range(TRIALS):
            for _, planted in permuted(sec, "page", None, rng):
                for c in CATS:
                    if planted[c] is not None:
                        found[c][sec.observed(planted[c])[c]] += 1
        for c in CATS:
            p = tails(sec, "page", f"t1297|{reading}|A|page", {(c, k) for k in found[c]})
            for k in sorted(found[c]):
                rows.append((reading, c, k, found[c][k], f"{k / E[c]:.3f}", f"{p[c, k]:.5f}",
                             "yes" if k / E[c] < 0.7 and p[c, k] < 0.01 else "no"))
    with open(dest, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(("reading", "pairs", "planted_count", "times_in_1000", "ratio", "p", "detected"))
        w.writerows(rows)

if __name__ == "__main__":
    main()
