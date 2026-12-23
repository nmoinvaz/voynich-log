#!/usr/bin/env python3
"""T1048: compare recount outputs with T793's stated numbers; write checks.csv.
usage: t1048_checks.py RESULTS_DIR T793_DIR   (standard library only)
Reading T793's units.csv is a post-hoc diagnostic made after the recount."""
import csv
import os
import sys

res, t793 = sys.argv[1:3]

# Stated in results/t793/README.md (first-usable-gap table) and the task text.
EXPECT = {
    "ZL1b": (449, 3, 0, 0), "ZL1c": (449, 3, 0, 0), "ZL1r": (451, 1, 0, 0),
    "ZL2b": (451, 1, 0, 0), "ZL3a": (451, 1, 0, 0), "IT2a": (303, 137, 12, 0),
    "CD2a": (80, 89, 209, 74), "RF1b-e": (312, 138, 2, 0), "RF1b-er": (312, 138, 2, 0),
    "FG2a": (0, 0, 0, 452), "GC2a": (0, 0, 0, 452), "VT0e": (0, 0, 0, 452),
}
PCT = {"ZL1b": "0.66", "ZL1c": "0.66", "ZL1r": "0.22", "ZL2b": "0.22", "ZL3a": "0.22",
       "IT2a": "32.96", "CD2a": "65.93", "RF1b-e": "30.97", "RF1b-er": "30.97"}
PRIMARY = {"pairs", "lines616", "it2a600", "ZL1b", "ZL1c", "ZL1r", "ZL2b", "ZL3a", "IT2a", "CD2a",
           "IT2a_changed149", "CD2a_pct", "IT2a_pct", "ZL_range"}


def rd(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def pairset(reading):
    return {(r["upper"], r["lower"]): r for r in rd(os.path.join(res, "reading" + reading, "pairs.csv"))}


def run(reading):
    counts = {r["edition"]: r for r in rd(os.path.join(res, "reading" + reading, "counts.csv"))}
    summ = {r["item"]: int(r["value"]) for r in rd(os.path.join(res, "reading" + reading, "summary.csv"))}
    pairs = pairset(reading)
    rows = []

    def add(cid, claim, want, got, cases=""):
        rows.append([reading, cid, claim, want, got, "pass" if str(want) == str(got) else "FAIL", cases])

    other = pairset("B" if reading == "A" else "A")
    only = sorted(set(pairs) - set(other))
    cases = ";".join(pairs[k]["upper_file_line"] + ">" + pairs[k]["lower_file_line"] for k in only)
    add("pairs", "T721 pairs on ZL3b", 452, summ["pairs_ZL3b"], cases if summ["pairs_ZL3b"] != 452 else "")
    add("lines616", "ZL3b P lines with a literal gap", 616, summ["ZL3b_P_lines_with_gap"])
    add("it2a600", "IT2a marks a gap on those lines", 600, summ["IT2a_marks_on_those"])
    for ed, (s, m, l, x) in EXPECT.items():
        c = counts[ed]
        got = (int(c["same"]), int(c["moved"]), int(c["lost"]), int(c["missing"]))
        bad = [] if got == (s, m, l, x) else [
            f"{r['file_line']} {r['upper']}>{r['lower']} {r['class']}"
            for r in rd(os.path.join(res, "reading" + reading, "cases.csv")) if r["edition"] == ed][:25]
        add(ed, f"{ed} same/moved/lost/missing of the pairs", "/".join(map(str, (s, m, l, x))),
            "/".join(map(str, got)), ";".join(bad))
    for ed, pct in PCT.items():
        add(f"{ed}_pct", f"{ed} changed share of 452 (%)", pct, counts[ed]["changed_pct"])
    add("IT2a_changed149", "IT2a different word or none (moved+lost)", 149,
        int(counts["IT2a"]["moved"]) + int(counts["IT2a"]["lost"]))
    add("IT2a_pct", "IT2a changed share (%, rounded)", 33, round(float(counts["IT2a"]["changed_pct"])))
    add("CD2a_pct", "CD2a changed share (%, rounded)", 66, round(float(counts["CD2a"]["changed_pct"])))
    zl = [int(counts[e]["same"]) for e in ("ZL1b", "ZL1c", "ZL1r", "ZL2b", "ZL3a")]
    add("ZL_range", "earlier ZL same-word count lies in 449..451", "True", str(all(449 <= v <= 451 for v in zl)))
    return rows, pairs


rows = []
for reading in ("A", "B"):
    r, pairs = run(reading)
    rows += r

# post-hoc: T793's published list of the 452 pairs
ref = set()
with open(os.path.join(t793, "units.csv"), newline="") as f:
    for r in csv.DictReader(f):
        if r["sample"] == "double":
            a, b = [x.split("/")[0] for x in r["requirements"].split()]
            ref.add((a, b))
for reading in ("A", "B"):
    mine = set(pairset(reading))
    d1, d2 = sorted(mine - ref), sorted(ref - mine)
    cases = ";".join(f"{k[0]}>{k[1]}" for k in d1 + d2)
    rows.append([reading, "units_posthoc", "pair set equals T793 units.csv 'double' (post-hoc diagnostic)",
                 f"0 differences", f"{len(d1)}+{len(d2)} differences",
                 "pass" if not d1 and not d2 else "FAIL", cases])

with open(os.path.join(res, "checks.csv"), "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["reading", "check", "claim", "expected", "observed", "status", "failing_cases_file_line"])
    w.writerows(rows)
for r in rows:
    if r[5] != "pass":
        print(r[0], r[1], r[3], r[4], r[5])
print("rows", len(rows), "B fails", sum(1 for r in rows if r[0] == "B" and r[5] != "pass"),
      "A fails", sum(1 for r in rows if r[0] == "A" and r[5] != "pass"))
