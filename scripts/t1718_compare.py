#!/usr/bin/env python3
"""T1718: compare the recount's files in OUT with T1712's printed values under plan.md's tolerances.

  t1718_compare.py OUT        writes OUT/checks.csv and prints the verdict
"""
import csv
import json
import math
import os
import sys

OUT = sys.argv[1]
DRAWS = 10000


def load(name):
    with open(os.path.join(OUT, name), encoding="utf-8") as fh:
        return json.load(fh)


def share_tol(a, b, n):
    pbar = (a + b + 1) / (2 * n + 2)
    return 4 * math.sqrt(2 * pbar * (1 - pbar) / n) + 0.5 / n


rows = []


def add(file, row, target, mine, ok, tol="", deciding=True):
    rows.append([file, row, target, mine, tol, "yes" if deciding else "no", "match" if ok else "FAIL"])


def exact(file, row, target, mine, deciding=True):
    add(file, row, target, mine, target == mine, "exact", deciding)


def three(file, row, target, mine, deciding=True):
    add(file, row, "%.3f" % target if isinstance(target, float) else target, "%.6f" % mine,
        abs(mine - target) < 0.0005 + 1e-12, "3 decimals", deciding)


def count(file, row, target, mine, n, bar=None, deciding=True):
    tol = share_tol(mine, target, n)
    ok = abs(mine - target) / n <= tol
    note = "share tol %.4f" % tol
    if bar:
        kind, v = bar
        ok_bar = mine <= v if kind == "max" else mine >= v
        ok = ok and ok_bar
        note += "; bar %s %d" % (kind, v)
    add(file, row, "%d of %d" % (target, n), "%d of %d" % (mine, n), ok, note, deciding)


def tail_rows(file, deciding, g, targets):
    nm, q99, mx, p = targets
    sd, q = g["null_sd"], g["q"]
    tol = 4 * math.sqrt(2) * sd / 100 + 0.0005
    add(file, "null mean", "%.3f" % nm, "%.6f" % g["null_mean"], abs(g["null_mean"] - nm) <= tol, "%.4f" % tol, deciding)
    f = 0.01 / (q["0.995"] - q["0.985"])
    se = math.sqrt(0.01 * 0.99 / DRAWS) / f
    tol = 4 * math.sqrt(2) * se + 0.0005
    add(file, "null q99", "%.3f" % q99, "%.6f" % q["0.99"], abs(q["0.99"] - q99) <= tol, "%.4f" % tol, deciding)
    beta = (q["0.999"] - q["0.99"]) / math.log(10)
    se = 1.2825 * beta
    tol = 4 * math.sqrt(2) * se + 0.0005
    add(file, "null largest", "%.3f" % mx, "%.6f" % g["max"], abs(g["max"] - mx) <= tol, "%.4f" % tol, deciding)
    hits = g["hits"]
    tol = share_tol(hits, 0, DRAWS)
    add(file, "p of the mean product", ".0001 (0 of 10000)", "%.4f (%d of 10000)" % (g["p"], hits),
        hits / DRAWS <= tol, "tol %.5f" % tol, deciding)


for name, dec in (("IT2a", True), ("GC2a", False)):
    c, s = load("cells_%s.json" % name), load("score_%s.json" % name)
    exact(name, "lines", c["lines_target"], c["lines"], dec)
    exact(name, "mid-line tokens", c["mid_line_tokens_target"], c["mid_line_tokens"], dec)
    exact(name, "listed words with a different mid-line count", 0, len(c["word_count_mismatches"]), dec)
    exact(name, "twins e / i", "12 / 8", "%d / %d" % (c["twins"]["e"], c["twins"]["i"]), dec)
    if name == "IT2a":
        exact(name, "cells with V >= 1", 323, c["cells"])
        exact(name, "products", 574, c["products"])
        exact(name, "products e / i", "440 / 134", "%d / %d" % (c["products_by_class"]["e"], c["products_by_class"]["i"]))
        exact(name, "units", 71, c["units"])
        exact(name, "units e / i", "40 / 31", "%d / %d" % (c["units_by_class"]["e"], c["units_by_class"]["i"]))
        exact(name, "pages", 48, c["pages"])
        G = s["groups"]
        three(name, "mean product", 1.042, G["all"]["stat"])
        three(name, "e mean product", 0.533, G["e"]["stat"])
        three(name, "i mean product", 2.714, G["i"]["stat"])
        three(name, "Currier A mean product", -0.015, G["Currier A"]["stat"])
        exact(name, "Currier A units", 2, s["unit_by_language"].get("A", 0))
        three(name, "Currier B mean product", 1.050, G["Currier B"]["stat"])
        exact(name, "Currier B units", 69, s["unit_by_language"].get("B", 0))
        three(name, "e, Currier B mean product (T1696)", 0.538, G["e, Currier B"]["stat"], False)
        three(name, "i, Currier B mean product (T1696)", 2.714, G["i, Currier B"]["stat"], False)
        three(name, "mean over page and class (T1696)", 1.126, s["unit_mean"]["stat"], False)
        tail_rows(name, True, G["all"], (-0.003, 0.222, 0.394, 0.0001))
    else:
        exact(name, "products", 686, c["products"], False)
        exact(name, "units", 77, c["units"], False)
        exact(name, "units e / i", "40 / 37", "%d / %d" % (c["units_by_class"]["e"], c["units_by_class"]["i"]), False)
        G = s["groups"]
        three(name, "mean product", 0.932, G["all"]["stat"], False)
        three(name, "e mean product", 0.488, G["e"]["stat"], False)
        three(name, "i mean product", 2.092, G["i"]["stat"], False)
        three(name, "Currier B mean product", 0.932, G["Currier B"]["stat"], False)
        three(name, "mean over page and class (T1696)", 1.318, s["unit_mean"]["stat"], False)
        tail_rows(name, False, G["all"], (-0.007, 0.212, 0.368, 0.0001))
    for kind, target, n in (("calibration", 0, 20), ("forecast", 1000, 1000), ("control", 20, 20)):
        r = load("%s_%s.json" % (kind, name))
        count(name, kind + ", p < .01", target, r["below_01"], n, tuple(r["bar"]), dec)

if os.path.exists(os.path.join(OUT, "size_IT2a.json")):
    z = load("size_IT2a.json")
    count("IT2a", "size, independent copies with p < .01", 7, z["below_01"], 1000, None, False)
    count("IT2a", "size, independent copies with p <= .05", 47, z["at_or_below_05"], 1000, None, False)
    add("IT2a", "size, copy mean product median / largest", "-.003 / .232",
        "%.4f / %.4f" % (z["stat_median"], z["stat_max"]), True, "reported", False)

it = load("score_IT2a.json")["groups"]["all"]["p"]
add("IT2a", "call", "supported", "supported" if it < 0.01 else ("refuted" if it > 0.05 else "mixed"),
    it < 0.01, "p < .01")

with open(os.path.join(OUT, "checks.csv"), "w", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(["file", "row", "target", "mine", "tolerance", "deciding", "result"])
    w.writerows(rows)
fails = [r for r in rows if r[6] == "FAIL"]
dfails = [r for r in fails if r[5] == "yes"]
print(len(rows), "rows;", len(fails), "fail;", len(dfails), "deciding fail")
for r in fails:
    print(r)
print("verdict:", "supported" if not dfails else "refuted")
