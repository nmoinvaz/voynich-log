"""Judge the recount against the deciding values of plan.md. Usage: t1702_blind.py"""
import csv
import json
import math
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "results/t1702"
z = json.loads((OUT / "recount_ZL3b.json").read_text())
it = json.loads((OUT / "recount_IT2a.json").read_text())
g = z["groups"]
rows = []


def add(ident, name, target, own, tol, printed, ok=None):
    if ok is None:
        ok = abs(own - target) <= tol
    rows.append([ident, name, printed, f"{own:.6g}", f"{tol:.6g}", "pass" if ok else "fail"])


def pooled(hits_t, n_t, hits_o, n_o, half):
    share = (hits_t + hits_o + 1) / (n_t + n_o + 2)
    return 4 * math.sqrt(share * (1 - share) * (1 / n_t + 1 / n_o)) + half


add("D1", "cells with keyed V >= 1", 143, g["all"]["keyed"]["cells"], 0, "143")
add("D2", "x", 2.780, g["all"]["x"], .0005, "2.780")
add("D3", "x0", 3.576, g["all"]["x0"], .0005, "3.576")
add("D4", "x / x0", .777, g["all"]["ratio"], .0005, ".777")
for ident, name, side in (("D5", "p with keys", "keyed"), ("D6", "p0 without keys", "plain")):
    hits = g["all"][side]["hits"]
    tol = pooled(1, 10001, hits + 1, 10001, .00005)
    add(ident, name, 1 / 10001, g["all"][side]["p"], tol, ".0001")
k = g["all"]["keyed"]
se = (k["q99_hi"] - k["q99_lo"]) / 2
add("D7", "keyed null 99th percentile", 1.278, k["q99"], 4 * math.sqrt(2) * se + .0005, "1.278")
for ident, name, key, target, n in (("D8", "forecast copies above", "forecast", 1000, 1000),
                                    ("D9", "control copies above", "control", 20, 20),
                                    ("D10", "null arm copies above", "null_arm", 0, 20)):
    own = z[key]["above"]
    tol = n * pooled(target, n, own, n, .5 / n)
    add(ident, name, target, own, tol, f"{target} of {n}")
c = z["calibration"]
se = (c["med_hi"] - c["med_lo"]) / 2
add("D11", "calibration ratio", .805, c["median"], 4 * math.sqrt(2) * se + .0005, ".805")
add("D12", "x / x0, e runs", .862, g["e"]["ratio"], .0005, ".862")
add("D13", "x / x0, i runs", .726, g["i"]["ratio"], .0005, ".726")
add("D14", "IT2a x / x0", .774, it["groups"]["all"]["ratio"], .0005, ".774")
with open(OUT / "blind.csv", "w", newline="") as handle:
    writer = csv.writer(handle, lineterminator="\n")
    writer.writerow(["id", "value", "target", "recount", "tolerance", "result"])
    writer.writerows(rows)
