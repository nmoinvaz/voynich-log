#!/usr/bin/env python3
"""Compare T819's numbers with the recount: t1292_checks.py JSONDIR OUT.csv"""
import csv
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1292_reviewed as V
from t1292_recount import t661_law
from t1292_lib import binom_pmf

IN = Path(sys.argv[1])
d = {t: json.loads((IN / f"{t}.json").read_text()) for t in ("t653", "t661", "t679", "t765")}
rows = []


def add(name, theirs, mine, tol, deciding, ok):
    rows.append((name, theirs, mine, tol, "yes" if deciding else "no", "yes" if ok else "no"))


def exact(name, theirs, mine, deciding=True, digits=0):
    add(name, theirs, f"{mine:.{digits}f}", "exact", deciding, f"{mine:.{digits}f}" == f"{theirs:.{digits}f}")


def count(name, theirs, n, p, N=None, deciding=True):
    """N is the number of draws behind p; None means p is exact."""
    q = p if N is None else (N * p + 1) / (N + 2)
    var = n * q * (1 - q) + (0 if N is None else n * n * q * (1 - q) / N)
    tol = 3 * math.sqrt(var)
    add(name, theirs, f"{n * p:.2f}", f"{tol:.2f}", deciding, abs(theirs - n * p) <= tol + 1e-9)


def bar(name, theirs, mine):
    add(name, theirs, mine, "exact", True, theirs == mine)


def yes(flag):
    return "yes" if flag else "no"


a = d["t653"]
for label, key, theirs in (("original fixed", "fixed", 20), ("fixed seed 819", "fixed", 20),
                           ("binomial", "bin", 20), ("weak", "weak", 0)):
    count(f"F732 ZL3b opening {label} /20", theirs, 20, a["p_" + key])
for label, key in (("original fixed", "fixed"), ("fixed seed 819", "fixed"), ("binomial", "bin"),
                   ("weak", "weak")):
    count(f"F732 ZL3b all-position {label} /20", 20, 20, a["all_" + key] / 20)
count("F732 ZL3b opening binomial /200", 199, 200, a["p_bin"])
count("F732 ZL3b opening fixed /200", 200, 200, a["p_fixed"])
bar("F732 bar met", "yes", yes(a["run_bin"] == 20 and a["all_bin"] >= 18))
exact("F732 eligible openings", 3939, a["eligible"])
exact("F732 fixed plant", 197, a["plant"])
exact("F732 least changes to detect", 158, a["need"])
exact("F732 binomial SD", 13.7, a["sd"], False, 1)
exact("F732 SDs below mean", 2.9, (a["plant"] - a["need"]) / a["sd"], False, 1)
exact("F732 exact per-draw percent", 99.85, 100 * a["p_bin"], False, 2)
exact("F732 chance of 20 of 20 percent", 97, 100 * a["p_bin"] ** 20, False)

values = {"ZL": (10, 8, 117, 190, 131, 128, 3, 9), "IT": (13, 4, 93, 189, 127, 126, 1, 6),
          "GC": (5, 9, 88, 182, 124, 124, 0, 14)}
data = V.lines_by_reading()
for key, (b, weak, b200, cap200, ceil, target, gap, first_miss) in values.items():
    r = d["t661"][key]
    head = f"F757 {key}"
    count(head + " original fixed /20", 20, 20, r["p_fixed"])
    count(head + " fixed seed 819 /20", 20, 20, r["p_fixed"])
    count(head + " binomial /20", b, 20, r["p_bin"])
    count(head + " weak /20", weak, 20, r["p_weak"])
    count(head + " binomial /200", b200, 200, r["p_bin"])
    count(head + " fixed /200", 200, 200, r["p_fixed"])
    count(head + " capped /200", cap200, 200, r["p_capped"])
    bar(head + " bar met", "no", yes(r["run_bin"] >= 18))
    exact(head + " ceiling", ceil, r["ceiling"])
    exact(head + " target", target, r["target"])
    exact(head + " ceiling minus target", gap, r["gap"])
    dist, _ = t661_law(V.sequences(data[key]))
    false = sum(v for k, v in dist.items() if k >= r["crit"])
    count(head + " unplanted false alarms /20", 0, 20, false, deciding=False)
    add(head + " goal above ceiling percent", "30 to 70", f"{100 * r['above_bin']:.1f}", "inside range",
        False, 30 <= 100 * r["above_bin"] <= 70)
    exact(head + " binomial goal SD", 11, math.sqrt(r["target"] * (1 - r["target"] / r["windows"])), False)
    exact(head + " mean plus 26 equals target", target, r["mean"] + 26, False)

for key, (edges, size) in {"ZL": (624, 374), "IT": (None, None), "GC": (None, None)}.items():
    r = d["t679"][key]
    head = f"F763 {key}"
    for label, form, theirs in (("original fixed", "fixed", 20), ("fixed seed 819", "fixed", 20),
                                ("binomial", "bin", 20), ("weak", "weak", 0)):
        count(f"{head} {label} /20", theirs, 20, r["p_" + form], r["N_" + form])
    count(head + " binomial /200", 200, 200, r["p_bin"], r["N_bin"])
    count(head + " fixed /200", 200, 200, r["p_fixed"], r["N_fixed"])
    bar(head + " bar met", "yes", yes(r["run_bin"] >= 18))
    if edges:
        exact(head + " later edges", edges, r["edges"])
        exact(head + " plant", size, r["size"])
        exact(head + " binomial SD", 12, r["sd"], False)
    lines = data[key]
    slots, info, pairs = V.R.t679_units(lines)
    f = V.R.Formula(slots, info, pairs)
    from random import Random
    rng = Random(819)
    clean = sum(f.detect(0, rng) for _ in range(20))
    count(head + " unplanted false alarms /20", 0, 20, clean / 20, deciding=False)

table = {"ZL_A": (20, 15, 18, 2, 173, 174, 40.5, 1), "ZL_B": (19, 19, 19, 5, 183, 191, 56.0, 0),
         "IT_A": (19, 19, 19, 6, 180, 180, 39.7, 2), "IT_B": (19, 19, 16, 4, 168, 191, 55.0, 1)}
for key, (logged, seeded, b, weak, b200, f200, swaps, false) in table.items():
    r = d["t765"][key]
    head = f"F857 {key.replace('_', ' ')}"
    count(head + " original fixed /20", logged, 20, r["p_fixed"], r["N_fixed"])
    count(head + " fixed seed 819 /20", seeded, 20, r["p_fixed"], r["N_fixed"])
    count(head + " binomial /20", b, 20, r["p_bin"], r["N_bin"])
    count(head + " weak /20", weak, 20, r["p_weak"], r["N_weak"])
    count(head + " binomial /200", b200, 200, r["p_bin"], r["N_bin"])
    count(head + " fixed /200", f200, 200, r["p_fixed"], r["N_fixed"])
    if key.startswith("ZL"):
        bar(head + " bar met", "yes", yes(r["run_bin"] >= 16))
    tol = 3 * r["swaps_sd"] * math.sqrt(2 / 200) + 0.05
    add(head + " mean accepted swaps", swaps, f"{r['swaps']:.2f}", f"{tol:.2f}", False,
        abs(swaps - r["swaps"]) <= tol)
    add(head + " binomial SD percent of swaps", "13 to 16", f"{100 * r['bin_sd_share']:.1f}",
        "inside range", False, 13 <= round(100 * r["bin_sd_share"]) <= 16)
    exact(head + " needed gain", 0.029, r["needed"], False, 3)
    count(head + " unplanted false alarms /20", false, 20, 0.05, deciding=False)
for key, theirs, p in (("A", 88, 0.865), ("B", 98, 0.915)):
    exact(f"F857 ZL {key} chance of 16 or more percent", theirs, 100 * sum(binom_pmf(20, p)[16:]), False)

with open(sys.argv[2], "w", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(("name", "T819", "recount", "tolerance", "deciding", "pass"))
    w.writerows(rows)
dec = [r for r in rows if r[4] == "yes"]
print(len(rows), "rows;", len(dec), "deciding;", sum(r[5] == "no" for r in dec), "deciding failures")
for r in rows:
    if r[5] == "no":
        print(r)
