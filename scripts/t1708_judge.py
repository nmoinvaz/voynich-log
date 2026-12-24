"""T1708: judge recounted values against T841's logged values. Standard library only.

usage: python3 -I -B scripts/t1708_judge.py OUT VARIANT OUTFILE
Reads OUT/inventory.csv (rows of VARIANT), gate.csv, draws.csv.
"""
import csv
import math
import os
import sys

TARGET = {  # reading, scope: paragraphs, pairs, S, null, reduction
    ("ZL", "Pooled"): (258, 1628, "2.916", "4.411", "33.89"),
    ("IT", "Pooled"): (258, 1588, "2.936", "4.455", "34.10"),
    ("ZL", "A"): (123, 740, "3.054", "4.785", "36.17"),
    ("ZL", "B"): (135, 888, "2.802", "4.100", "31.66"),
    ("IT", "A"): (121, 710, "3.032", "4.778", "36.54"),
    ("IT", "B"): (137, 878, "2.858", "4.194", "31.86"),
}
OMIT = {"ZL": (452, 0), "IT": (486, 0)}
GATE = {"ZL": (4, 100), "IT": (3, 100)}
P_TARGET_HITS = 0
N_DRAWS = 9999
DECIDING_P = ("Pooled",)


def count_tol(kt, ko, n=100):
    if kt in (0, n) or ko in (0, n):
        pb = (kt + ko + 1) / (2 * n + 2)
        se_t = se_o = math.sqrt(n * pb * (1 - pb))
    else:
        se_t = math.sqrt(n * kt / n * (1 - kt / n))
        se_o = math.sqrt(n * ko / n * (1 - ko / n))
    return 4 * math.sqrt(se_t ** 2 + se_o ** 2) + 0.5


def p_tol(ht, ho, n):
    pt, po = (1 + ht) / (n + 1), (1 + ho) / (n + 1)
    floor = min(ht, ho) == 0 or max(ht, ho) >= n
    if floor:
        pb = (ht + ho + 1) / (2 * n + 2)
        se_t = se_o = math.sqrt(pb * (1 - pb) / n)
    else:
        se_t = math.sqrt(pt * (1 - pt) / n)
        se_o = math.sqrt(po * (1 - po) / n)
    return 4 * math.sqrt(se_t ** 2 + se_o ** 2) + 0.00005


def main():
    OUT, variant, outfile = sys.argv[1:4]
    inv = [r for r in csv.DictReader(open(os.path.join(OUT, "inventory.csv"))) if r["variant"] == variant]
    rows = []

    def add(item, reading, scope, target, mine, tol, ok, deciding):
        rows.append([item, reading, scope, target, mine, tol, "pass" if ok else "FAIL", deciding])

    for r in inv:
        rd, sc = r["reading"], r["scope"]
        tp, tq, ts, tn, tr = TARGET[(rd, sc)]
        dec = "yes"
        add("paragraphs", rd, sc, tp, r["paragraphs"], "exact", int(r["paragraphs"]) == tp, dec)
        add("pairs", rd, sc, tq, r["pairs"], "exact", int(r["pairs"]) == tq, dec)
        add("S", rd, sc, ts, r["S"], "3 decimals", r["S"] == ts, dec)
        add("null_mean", rd, sc, tn, r["null_mean"], "3 decimals", r["null_mean"] == tn, dec)
        add("reduction_pct", rd, sc, tr, r["reduction_pct"], "2 decimals", r["reduction_pct"] == tr, dec)
        if sc == "Pooled":
            so, eo = OMIT[rd]
            add("short_omitted", rd, sc, so, r["short_omitted"], "exact", int(r["short_omitted"]) == so, dec)
            add("empty_omitted", rd, sc, eo, r["empty_omitted"], "exact", int(r["empty_omitted"]) == eo, dec)
    gate = {r["reading"]: r for r in csv.DictReader(open(os.path.join(OUT, "gate.csv")))}
    for rd in ("ZL", "IT"):
        if rd not in gate:
            continue
        g = gate[rd]
        kn, ko_pl = int(g["negatives_called_of_100"]), int(g["plants_called_of_100"])
        tn_, tp_ = GATE[rd]
        tol = count_tol(tn_, kn)
        add("negatives_called_of_100", rd, "gate", tn_, kn, "%.2f" % tol, abs(tn_ - kn) <= tol, "yes")
        tol = count_tol(tp_, ko_pl)
        add("plants_called_of_100", rd, "gate", tp_, ko_pl, "%.2f" % tol, abs(tp_ - ko_pl) <= tol, "yes")
        add("gate_bar_met", rd, "gate", "1", g["bar_met"], "neg<=10 and plants>=80", g["bar_met"] == "1", "yes")
    pth = os.path.join(OUT, "draws.csv")
    if os.path.exists(pth):
        for r in csv.DictReader(open(pth)):
            rd, ho, n = r["reading"], int(r["hits_at_or_below"]), int(r["draws"])
            tol = p_tol(P_TARGET_HITS, ho, n)
            pt, po = (1 + P_TARGET_HITS) / (n + 1), (1 + ho) / (n + 1)
            add("shuffle_p", rd, "Pooled", ".0001", r["p"], "%.5f" % tol, abs(pt - po) <= tol, "yes")
            add("call_p_le_.05", rd, "Pooled", "1", int(po <= 0.05), "p<=.05", po <= 0.05, "yes")
    with open(outfile, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["item", "reading", "scope", "T841", "recount", "tolerance", "result", "deciding"])
        w.writerows(rows)
    fails = [r for r in rows if r[6] == "FAIL"]
    print("rows", len(rows), "fail", len(fails))


if __name__ == "__main__":
    main()
