#!/usr/bin/env python3
"""Judge the recount under the reviewed conventions. Usage: t1051_compare.py DL WT OUT"""
import csv
import subprocess
import sys
from collections import Counter
from itertools import combinations, product
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t1051_recount as r

JUDGED = dict(r.CONV, glyph="char", pages="rv")
# name, convention, other value, meaning of the judged value, meaning of the other
STEPS = [
    ("glyph length", "glyph", "tok", "one per transliteration character, so ch is 2",
     "EVA glyphs: ch, sh, cth, ckh, cph, cfh are 1 (blind)"),
    ("pages", "pages", "all", "f<n>r/v pages only", "fRos too (blind)"),
    ("alternative [a:b]", "alt", "last", "first reading", "last reading"),
    ("apostrophe", "apos", "drop", "kept as a unit", "dropped"),
    ("unreadable ?", "quest", "drop", "kept as a unit", "dropped"),
    ("@nnn; code", "at", "chars", "one unit", "one unit per character"),
    ("bin edges", "bin", "floor", "1-10, 11-20, ...", "0-9, 10-19, ..."),
]
CONTROLS = [("bridge omitted lines", "pairs", "bridge"), ("page-only strata", "stratum", "page")]


def toy():
    """Exact tail against full enumeration, with a missing line and a page break."""
    lines = []
    for page, n, size, flag in [("x", 1, 0, 1), ("x", 2, 0, 1), ("x", 3, 1, 0), ("x", 5, 0, 0),
                                ("x", 6, 1, 1), ("y", 1, 0, 1), ("y", 2, 0, 0), ("y", 3, 0, 1)]:
        lines.append(dict(id=len(lines), page=page, number=n, size=size, flag=flag))
    edges = [(0, 1), (1, 2), (3, 4), (5, 6), (6, 7)]
    groups = r.strata(lines, r.CONV)
    choices = [list(combinations(ids, sum(lines[i]["flag"] for i in ids)))
               for ids in groups.values()]
    tally = Counter()
    for pick in product(*choices):
        on = {i for part in pick for i in part}
        tally[sum(a in on and b in on for a, b in edges)] += 1
    total = sum(tally.values())
    for s in range(max(tally) + 2):
        assert r.exact_tail(lines, groups, edges, s) == (
            sum(v for k, v in tally.items() if k >= s), total), s
    mean = r.exact_mean(lines, groups, edges)
    assert mean == r.Fraction(sum(k * v for k, v in tally.items()), total)
    return total, dict(sorted(tally.items()))


def table(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main():
    r.below_normal()
    dl, wt, out = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
    lines, pairs, total, groups, edgesets, got = r.counts(dl, JUDGED)
    cases = [list(x.values()) for x in table(out / "checks.csv") if x["kind"] == "counts"]
    assert len(cases) == 21

    # Strata, one by one, against the saved T833 table
    mine = {(page, 10 * size + 1): (len(ids), sum(lines[i]["flag"] for i in ids), ids)
            for (page, size), ids in groups.items()}
    theirs = {(x["page"], int(x["length_min"])): (int(x["lines"]), int(x["disagreements"]))
              for x in table(wt / "results/t833/bins.csv")}
    for key in sorted(mine.keys() | theirs.keys()):
        a, b = mine.get(key), theirs.get(key)
        if a is None or b is None or a[:2] != b:
            where = " ".join(f"ZL3b-n.txt:{lines[i]['zl_at']}" for i in a[2]) if a else ""
            cases.append(["strata", key[0], f"stratum {key[1]}", b, a and a[:2], "FAIL", where])
    strata_bad = len(cases) - 21
    cases.append(["strata", "all", "strata equal to t833/bins.csv", len(theirs),
                  len(mine) - strata_bad, "FAIL" if strata_bad else "pass", ""])

    # The exact means against the saved T833 table
    for x in table(wt / "results/t833/score.csv"):
        if x["arm"] == "all":
            value = f"{float(got[x['scope']]['mean']):.6f}"
            cases.append(["mean", x["scope"], "t833 exact_mean", x["exact_mean"], value,
                          "pass" if value == x["exact_mean"] else "FAIL", ""])

    # Lines whose bin differs under the blind reading
    blind = r.counts(dl, r.CONV)[0]
    at = {(x["page"], x["number"]): x for x in lines}
    moved = [[x["page"], x["number"], f"ZL3b-n.txt:{x['zl_at']}", x["n"], x["size"],
              at[x["page"], x["number"]]["n"], at[x["page"], x["number"]]["size"]]
             for x in blind if x["size"] != at[x["page"], x["number"]]["size"]]
    r.write(out / "blind_bins.csv", ["page", "number", "case", "blind_length", "blind_bin",
                                     "judged_length", "judged_bin"], moved)

    # One convention changed at a time
    steps = []
    for name, key, value, ours, other in STEPS + [(n, k, v, "", "") for n, k, v in CONTROLS]:
        alt = r.counts(dl, dict(JUDGED, **{key: value}))[5]
        p = alt["pooled"]
        bad = sum(alt[s][q] != r.PUBLISHED[s][q] for s in alt
                  for q in ("lines", "differ", "mobile", "pairs", "s"))
        far = sum(abs(alt[s]["mean"] - r.Fraction(r.PUBLISHED[s]["mean"])) > 1 for s in alt)
        steps.append([name, ours, other or value, p["lines"], p["differ"], p["mobile"], p["pairs"],
                      p["s"], f"{float(p['mean']):.4f}", bad, far])
    r.write(out / "unstated.csv", ["step", "judged", "alternative", "lines", "differ", "mobile",
                                   "pairs", "s", "exact_mean", "integer_fails", "mean_fails"], steps)

    bridged = r.counts(dl, dict(JUDGED, pairs="bridge"))[1]
    for a, b in sorted(set(bridged) - set(pairs)):
        cases.append(["control", "all", "pair added by bridging", "absent", "present", "pass",
                      f"ZL3b-n.txt:{lines[a]['zl_at']} ZL3b-n.txt:{lines[b]['zl_at']}"])
    drop = table(wt / "results/t832/flags.csv")
    cases.append(["t832", "all", "T832 flagged IDs", 0, len(drop), "pass" if not drop else "FAIL", ""])
    size, dist = toy()
    cases.append(["toy", "all", f"exact tail against {size} assignments", "equal", "equal", "pass", ""])

    r.write(out / "checks.csv",
            ["kind", "scope", "quantity", "published", "recount", "result", "case"], cases)
    for row in cases:
        print(*row[:6])
    print("blind bins moved", len(moved), "toy", size, dist)
    for row in steps:
        print(*row, sep=" | ")


if __name__ == "__main__":
    main()
