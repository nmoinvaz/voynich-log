#!/usr/bin/env python3
"""T1299: merge checks_blind.csv and checks_reviewed.csv into checks.csv. usage: t1299_merge.py RESULTS_DIR"""
import csv
import os
import sys

d = sys.argv[1]
out = []
for conv in ("blind", "reviewed"):
    with open(os.path.join(d, "blind_checks.csv" if conv == "blind" else "checks_reviewed.csv")) as fh:
        for row in csv.DictReader(fh):
            row["convention"] = conv
            out.append(row)
cols = ["convention", "source", "row", "mine", "t620", "match", "deciding", "where"]
with open(os.path.join(d, "checks.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n", quoting=csv.QUOTE_ALL)
    w.writeheader()
    w.writerows(out)
for conv in ("blind", "reviewed"):
    rows = [r for r in out if r["convention"] == conv]
    dec = [r for r in rows if r["deciding"] == "yes"]
    print(conv, "rows", len(rows), "fail", sum(r["match"] == "NO" for r in rows), "deciding", len(dec),
          "deciding fail", sum(r["match"] == "NO" for r in dec))
