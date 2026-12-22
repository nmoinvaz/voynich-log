"""T868: compare my recount (results/t868/mine_*.csv) with results/t863. Usage: t868_compare.py DIR863 DIR868"""
import csv, sys
from fractions import Fraction
from pathlib import Path

d863, d868 = Path(sys.argv[1]), Path(sys.argv[2])
rd = lambda p: list(csv.DictReader(open(p)))
rows = []


def sig3(a, b):
    a, b = float(a), float(b)
    return f"{a:.3g}" == f"{b:.3g}"


def add(check, key, mine, theirs, ok, src):
    rows.append(dict(check=check, key=key, mine=mine, t863=theirs, match=int(ok), source=src))


cov = {r["reading"]: r for r in rd(d863 / "coverage.csv")}
for r in rd(d868 / "mine_coverage.csv"):
    t = cov[r["reading"]]
    for mk, tk in (("keys", "keys"), ("duplicate", "duplicate"), ("under_two", "under_two"), ("invalid", "invalid"), ("kept", "kept"), ("mixed", "mixed")):
        add("coverage", f"{r['reading']}.{mk}", r[mk], t[tk], r[mk] == t[tk], "results/t863/coverage.csv")
readme = {"ZL3b": (1072, 1028), "IT2a": (945, 882)}
for r in rd(d868 / "mine_coverage.csv"):
    add("coverage", f"{r['reading']}.eligible_words", r["eligible"], readme[r["reading"]][0], int(r["eligible"]) == readme[r["reading"]][0], "results/t863/README.md:Coverage")

sc = {(r["reading"], r["arm"]): r for r in rd(d863 / "score.csv")}
for r in rd(d868 / "mine_score.csv"):
    t = sc[r["reading"], r["arm"]]
    k = f"{r['reading']}.{r['arm']}"
    n = int(r["labels"]); X = int(r["X"]); lo, ls = int(r["later_o"]), int(r["later_slots"])
    for nm, mine, th, exact in (("X", X, t["X"], True), ("labels", n, t["labels"], True), ("later_o", lo, t["later_o"], True),
                                ("later_slots", ls, t["later_slots"], True), ("first_share", X / n, t["first_share"], False),
                                ("later_share", lo / ls, t["later_share"], False), ("expected_X", r["expected"], t["expected_X"], False),
                                ("upper_p", r["p"], t["upper_p"], False)):
        ok = (int(mine) == int(th)) if exact else sig3(mine, th)
        add("score", f"{k}.{nm}", mine, th, ok, "results/t863/score.csv")
    add("score", f"{k}.positive", int(float(r["p"]) <= .05), t["positive"], int(float(r["p"]) <= .05) == int(t["positive"]), "results/t863/score.csv")

R = {("ZL3b", "all"): ("70/115", "32/145", 46.78, "6.18e-9", 60.9, 22.1), ("IT2a", "all"): ("74/120", "28/150", 46.33, "1.10e-10", 61.7, 18.7),
     ("ZL3b", "clean"): ("45/79", "27/95", 33.75, "4.49e-4", 57.0, 28.4), ("IT2a", "clean"): ("74/120", "28/150", 46.33, "1.10e-10", 61.7, 18.7),
     ("ZL3b", "shared"): ("32/46", "9/59", 18.92, "4.63e-7", 69.6, 15.3), ("IT2a", "shared"): ("32/46", "9/59", 18.92, "4.63e-7", 69.6, 15.3)}
for r in rd(d868 / "mine_score.csv"):
    c = R[r["reading"], r["arm"]]
    n = int(r["labels"]); X = int(r["X"]); lo, ls = int(r["later_o"]), int(r["later_slots"])
    ok = (f"{X}/{n}" == c[0] and f"{lo}/{ls}" == c[1] and sig3(r["expected"], c[2]) and sig3(r["p"], float(c[3])) and
          f"{100*X/n:.1f}" == f"{c[4]:.1f}" and f"{100*lo/ls:.1f}" == f"{c[5]:.1f}")
    add("readme_table", f"{r['reading']}.{r['arm']}", f"{X}/{n} {lo}/{ls} {float(r['expected']):.2f} {float(r['p']):.3g}", " ".join(map(str, c[:4])), ok, "results/t863/README.md:table")

mine = {(r["reading"], r["page"], r["locus"]): r for r in rd(d868 / "mine_margins.csv")}
theirs = {(r["reading"], r["page"], r["locus"]): r for r in rd(d863 / "margins.csv")}
add("margins", "locus_set", len(mine), len(theirs), set(mine) == set(theirs), "results/t863/margins.csv")
bad = [k for k in set(mine) & set(theirs) if (mine[k]["n"], mine[k]["k"]) != (theirs[k]["n"], theirs[k]["k"])]
add("margins", "n_k_per_locus", f"{len(bad)} differ", "0 differ", not bad, "results/t863/margins.csv")
for k in sorted(set(mine) ^ set(theirs)):
    add("margins", "only_one_side:" + "/".join(k), k in mine, k in theirs, False, "results/t863/margins.csv")

# Gate: cut and exact call probability, odds 1 and 4
def dist(rows, odds):
    d = [Fraction(1)]
    for n, k in rows:
        p = Fraction(odds * k, n + (odds - 1) * k)
        nd = [Fraction(0)] * (len(d) + 1)
        for i, v in enumerate(d):
            nd[i] += v * (1 - p); nd[i + 1] += v * p
        d = nd
    return d

gate = rd(d863 / "gate.csv")
for g in gate:
    rr = [(int(r["n"]), int(r["k"])) for r in rd(d868 / "mine_margins.csv") if r["reading"] == g["reading"]]
    d0 = dist(rr, 1)
    cut = next(x for x in range(len(d0)) if sum(d0[x:]) <= Fraction(1, 20))
    p = float(sum(dist(rr, int(g["odds"]))[cut:]))
    add("gate", f"{g['reading']}.odds{g['odds']}.cut", cut, g["cut"], cut == int(g["cut"]), "results/t863/gate.csv")
    add("gate", f"{g['reading']}.odds{g['odds']}.exact_probability", f"{p:.8f}", g["exact_probability"], f"{p:.8f}" == g["exact_probability"], "results/t863/gate.csv")
    add("gate", f"{g['reading']}.labels", len(rr), g["labels"], len(rr) == int(g["labels"]), "results/t863/gate.csv")
    tr = [t for t in rd(d863 / "trials.csv") if t["reading"] == g["reading"] and t["odds"] == g["odds"]]
    calls = sum(int(t["call"]) for t in tr)
    consistent = all(int(t["call"]) == int(int(t["synthetic_X"]) >= cut) for t in tr)
    add("gate", f"{g['reading']}.odds{g['odds']}.calls_vs_trials", calls, g["calls"], calls == int(g["calls"]) and consistent and len(tr) == 200, "results/t863/trials.csv")

with open(d868 / "checks.csv", "w", newline="") as f:
    w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)
print(len(rows), "checks;", sum(1 - r["match"] for r in rows), "failed")
for r in rows:
    if not r["match"]: print(r)
