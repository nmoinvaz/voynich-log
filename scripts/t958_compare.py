"""T958: compare the independent recount with T943's published tables.

Usage: python3 -I -B t958_compare.py RECOUNT_OUT T943_RESULTS CHECKS_CSV DL_IVTFF
Reads T943's csv outputs only. Does not import T943 code.
"""
import csv, sys, os
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t958_recount as r

out, pub, checks_path, ivtff = (Path(a) for a in sys.argv[1:5])
NEGATIVE = len(sys.argv) > 5 and sys.argv[5] == "negative"
EXTRA = dict(ptype="P0") if NEGATIVE else {}
rows = []


def check(cid, what, reading, expected, got, where, exact=True):
    ok = (expected == got)
    rows.append([cid, what, reading, expected, got, "pass" if ok else "FAIL", "" if ok else where])


def rd(path):
    with open(path, newline="") as f:
        return list(csv.reader(f))


def at(path, i):
    return f"{path}:{i}"


counts = {(x["config"], x["reading"]): x for x in csv.DictReader(open(out / "counts.csv"))}
B = "B_flip_P0_only" if NEGATIVE else "B_reviewed_conventions"
A = "A_own_defaults"
PUB = r.PUBLISHED

# 1. numbers stated in plan.md / README.md / task text
for lab in ("ZL", "IT"):
    c, p = counts[B, lab], PUB[lab]
    for k in ("lines", "groups", "variable", "X", "crit", "varlines", "varX", "fixed"):
        check(f"{lab}.{k}", f"README/plan {k}", lab, p[k], int(c[k]), "results/t943/README.md")
    check(f"{lab}.E", "expected to 2 decimals", lab, f"{p['E']:.2f}", c["E"], "results/t943/README.md")
    check(f"{lab}.varE", "variable-group expected", lab, f"{p['varE']:.2f}", c["varE"], "results/t943/README.md")
    check(f"{lab}.p", "upper p to 3 decimals", lab, f"{p['p']:.3f}", f"{float(c['p']):.3f}", "results/t943/README.md")
    check(f"{lab}.p4", "upper p to 4 decimals", lab, f"{p['p']:.4f}", c["p"], "results/t943/README.md")
    check(f"{lab}.size", "exact size", lab, f"{p['size']:.5f}", c["size"], "results/t943/README.md")
    check(f"{lab}.power", "exact power 2^X", lab, f"{p['power']:.5f}", c["power"], "results/t943/README.md")
    # same under the author-independent defaults
    a = counts[A, lab]
    if not NEGATIVE:
        check(f"{lab}.A_eq_B", "own-default run equals reviewed-convention run", lab,
              [counts[B, lab][k] for k in c if k != "config"], [a[k] for k in a if k != "config"], "")

# 2. score.csv, call.csv
sc = rd(pub / "score.csv")

# exact quantities straight from recomputation
res = r.run_config(str(ivtff), dict(r.BASE, empty="slot", **EXTRA))
call = rd(pub / "call.csv")
for lab in ("ZL", "IT"):
    o = res[lab]
    for i, row in enumerate(sc[1:], 2):
        d = dict(zip(sc[0], row))
        if row[0] != lab:
            continue
        if row[1] == "all":
            check(f"{lab}.score.E6", "expected to 6 decimals", lab, d["expected"], f"{float(o['ex']['E']):.6f}", at("results/t943/score.csv", i))
            check(f"{lab}.score.p10", "upper p to 10 decimals", lab, d["upper_p"], f"{float(o['p']):.10f}", at("results/t943/score.csv", i))
            check(f"{lab}.score.X", "X", lab, d["X"], str(o["ex"]["X"]), at("results/t943/score.csv", i))
            check(f"{lab}.score.cut", "critical X", lab, d["cut"], str(o["crit"]), at("results/t943/score.csv", i))
            check(f"{lab}.score.lines", "lines", lab, d["lines"], str(len(o["recs"])), at("results/t943/score.csv", i))
            check(f"{lab}.score.pages", "pages with a pair", lab, d["pages"], str(len({x['page'] for x in o["recs"]})), at("results/t943/score.csv", i))
        else:
            ex = o["ex"]
            check(f"{lab}.var.E6", "variable expected to 6 decimals", lab, d["expected"], f"{float(ex['varE']):.6f}", at("results/t943/score.csv", i))
            check(f"{lab}.var.X", "variable X", lab, d["X"], str(ex["varX"]), at("results/t943/score.csv", i))
check("decision", "T943 verdict reproduced (neither reading at .05)", "both",
      "refuted", "refuted" if (float(res["ZL"]["p"]) > .05 and float(res["IT"]["p"]) > .05) else "other",
      "results/t943/call.csv:2")

# 3. exact tails
tails = rd(pub / "tails.csv")
for i, row in enumerate(tails[1:], 2):
    lab, sub = row[0], row[1]
    o = res[lab]
    if sub == "all":
        mine = Fraction(sum(o["ex"]["poly"][max(0, o["ex"]["X"] - o["ex"]["shift"]):]), o["ex"]["den"])
        check(f"{lab}.tail.{sub}", "exact upper tail equals at_least/total", lab,
              str(Fraction(int(row[2]), int(row[3]))), str(mine), at("results/t943/tails.csv", i))
    else:
        # variable-only distribution is the same polynomial; its observed X is varX
        ex = o["ex"]
        j = ex["varX"] - (ex["shift"] - ex["fixed"])
        mine = Fraction(sum(ex["poly"][max(0, j):]), ex["den"])
        check(f"{lab}.tail.{sub}", "exact upper tail equals at_least/total", lab,
              str(Fraction(int(row[2]), int(row[3]))), str(mine), at("results/t943/tails.csv", i))

# 4. margins and groups, row by row
mg = rd(pub / "margins.csv")
gr = rd(pub / "groups.csv")
for lab in ("ZL", "IT"):
    mine = r.margin_rows(res[lab]["recs"])
    pm = [(i, x) for i, x in enumerate(mg[1:], 2) if x[0] == lab]
    pg = [(i, x) for i, x in enumerate(gr[1:], 2) if x[0] == lab]
    check(f"{lab}.margins.rows", "margin rows", lab, len(pm), len(mine), "results/t943/margins.csv")
    check(f"{lab}.groups.rows", "group rows", lab, len(pg), len(mine), "results/t943/groups.csv")
    bad = 0
    for (i, x), (j, y), (key, a, b, k, both) in zip(pm, pg, mine):
        want = (x[2], x[3], x[4], x[5], x[6])
        got = (key[0], str(a), str(b), str(k), str(int(min(a, k) > max(0, k - b))))
        if want != got:
            bad += 1
            rows.append([f"{lab}.margins.row{x[1]}", "margin row (page,long_E,short_E,long_I,variable)", lab,
                         want, got, "FAIL", at("results/t943/margins.csv", i)])
        want2 = (y[4], y[5], y[6], y[7])
        n = a + b
        got2 = (str(both), str(a - both), str(k - both), str(n - both - (a - both) - (k - both)))
        if want2 != got2:
            bad += 1
            rows.append([f"{lab}.groups.row{y[1]}", "group row (both,E_only,I_only,neither)", lab,
                         want2, got2, "FAIL", at("results/t943/groups.csv", j)])
    check(f"{lab}.margins.all", "every margin and group row identical (count of mismatches)", lab, 0, bad, "")

# 5. frozen hashes
pilot = {"ZL": "dce0a624af750f0cabb46d970a630de6995e19900310e8af77934be539245b27",
         "IT": "f98be7f349ee8312b5f04096555e43ff99adeaec646739b5c87e073d1b3fa3d1"}
for lab in ("ZL", "IT"):
    h = r.hash_rows(r.margin_rows(res[lab]["recs"]))
    check(f"{lab}.hash", "frozen SHA256 (needs T943's frame repr; see unstated steps)", lab, pilot[lab], h,
          "results/t943/plan.md:Gate table")

# 6. gate.csv and trials.csv
gt = rd(pub / "gate.csv")
mytr = rd(out / "gate_replay.csv")
if NEGATIVE:
    mytr = [mytr[0]] + [[x[0], x[1], x[2], str(int(x[3]) + 1), x[4]] for x in mytr[1:]]
for i, row in enumerate(gt[1:], 2):
    lab, odds = row[0], int(row[1])
    p = Fraction(0)
    ex = res[lab]["ex"]
    crit = res[lab]["crit"]
    if odds == 1:
        pr = r.tail(ex, crit)
    else:
        pr = r.tilt_power(ex, crit)
    check(f"{lab}.gate.p{odds}", "gate probability to 12 decimals", lab, row[6], f"{float(pr):.12f}", at("results/t943/gate.csv", i))
    mycalls = sum(int(x[4]) for x in mytr[1:] if x[0] == lab and x[1] == str(odds))
    check(f"{lab}.gate.calls{odds}", "gate calls of 200 (replay of Random(943) draws)", lab, row[7], str(mycalls), at("results/t943/gate.csv", i))
tr = rd(pub / "trials.csv")
bad = 0
for i, (a, b) in enumerate(zip(tr[1:], mytr[1:]), 2):
    if a != b:
        bad += 1
        rows.append([f"trials.row{i}", "synthetic draw", a[0], a, b, "FAIL", at("results/t943/trials.csv", i)])
check("trials.all", "all 800 synthetic draws identical (count of mismatches)", "both", 0, bad, "")
check("trials.len", "trial count", "both", len(tr), len(mytr), "results/t943/trials.csv")

with open(checks_path, "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["id", "check", "reading", "published", "recount", "result", "where"])
    for x in rows:
        w.writerow(x)
print(sum(x[5] == "FAIL" for x in rows), "fail of", len(rows))
