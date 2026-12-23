"""T1390 checks. Usage: t1390_checks.py RECOUNT.json OUT.csv [label]"""
import csv, json, sys
from math import sqrt, comb
def fisher_p(a, b, c, d):
    n1, n2, k = a + b, c + d, a + c; n = n1 + n2
    return sum(comb(n1, x) * comb(n2, k - x) for x in range(a, min(n1, k) + 1)) / comb(n, k)
P156 = {"A": dict(tot=5.4e-11, o=.046, d=.16, y=.022, q=.023), "B": dict(tot=7.5e-31, d=.57, q=.45, y=.67, s=.57)}
res = json.load(open(sys.argv[1]))["result"]; lab = sys.argv[3] if len(sys.argv) > 3 else ""
rows = []
def add(deciding, item, target, own, ok, where):
    rows.append([deciding, item, target, own, "pass" if ok else "fail", where])
T = {"A": dict(or_=1.4973668853092226, strata=8, lo=1.2699408067893223, hi=1.7999817037295214),
     "B": dict(or_=1.1515973457595519, strata=10, lo=1.0124549074416316, hi=1.3658975105120872)}
R156 = {  # line-first n, share %, mid n, share %
    "A": dict(tot=(1295, 84.8, 9024, 77.1), ordinary=80.6, o=(259, 79.5, 1540, 74.5), d=(235, 92.8, 1402, 90.5), y=(216, 83.8, 397, 76.6), q=(196, 84.2, 896, 77.6)),
    "B": dict(tot=(1912, 86.1, 19869, 75.0), ordinary=86.7, d=(369, 92.7, 1143, 92.7), q=(300, 92.7, 3832, 92.2), y=(299, 84.6, 503, 85.5), s=(293, 94.2, 241, 94.2))}
for lg in "AB":
    r, t = res[lg], T[lg]
    add("yes", f"{lg} strata", t["strata"], r["strata"], r["strata"] == t["strata"], "results/t162_169.md:3-7")
    add("yes", f"{lg} MH OR full", t["or_"], r["or_"], abs(r["or_"] - t["or_"]) < 1e-9, "results/t162_169.md:9")
    add("yes", f"{lg} MH OR 3 dp (F164)", round(t["or_"], 3), round(r["or_"], 3), round(r["or_"], 3) == round(t["or_"], 3), "findings.csv:F164")
    add("yes", f"{lg} MH OR 2 dp (table)", round(t["or_"], 2), round(r["or_"], 2), round(r["or_"], 2) == round(t["or_"], 2), "results/t162_169.md:5-6")
    add("yes", f"{lg} OR below bar 1.5", "True", str(r["or_"] < 1.5), r["or_"] < 1.5, "tasks.csv:T162")
    for k, i in (("lo", 0), ("hi", 1)) if r["boot"][0] is not None else ():
        se_t = r["boot_sd200"][i]; se_o = se_t * sqrt(200 / 2000)
        tol = 4 * sqrt(se_t ** 2 + se_o ** 2) + 0.005
        add("no", f"{lg} bootstrap {k}", t[k], round(r["boot"][i], 4), abs(r["boot"][i] - t[k]) <= tol, f"tol {tol:.4f}; results/t162_169.md:9")
    ast = {g: a for g, a in r["all_strata"].items() if a[0] + a[1] > 0}
    def share(g, side):
        a = ast[g]; n = a[0] + a[1] if side == 0 else a[2] + a[3]
        return n, round(100 * a[0] / n, 1) if side == 0 else round(100 * a[2] / n, 1)
    for g, v in R156[lg].items():
        if g in ("tot", "ordinary"): continue
        if g not in ast:
            add("no", f"{lg} T156 {g}", v, "absent", False, "results/t156_161.md:5-15"); continue
        own = (*share(g, 0), *share(g, 1))
        add("no", f"{lg} T156 opening {g} (n1,%1,n2,%2)", v, own, tuple(own) == tuple(v), "results/t156_161.md:5-15")
        a = ast[g]; pv = fisher_p(a[0], a[1], a[2], a[3]); tp = P156[lg][g]
        add("no", f"{lg} T156 opening {g} one-sided Fisher p", tp, float("%.2g" % pv), float("%.2g" % pv) == tp, "results/t156_161.md:5-15")
    fa = sum(a[0] + a[1] for a in ast.values()); fw = sum(a[0] for a in ast.values())
    ma = sum(a[2] + a[3] for a in ast.values()); mw = sum(a[2] for a in ast.values())
    v = R156[lg]["tot"]
    own = (fa, round(100 * fw / fa, 1), ma, round(100 * mw / ma, 1))
    add("no", f"{lg} T156 pooled all openings (n1,%1,n2,%2)", v, own, own == tuple(v), "results/t156_161.md:5-15")
    a_ = sum(a[0] for a in ast.values()); b_ = sum(a[1] for a in ast.values()); c_ = sum(a[2] for a in ast.values()); d_ = sum(a[3] for a in ast.values())
    pv = fisher_p(a_, b_, c_, d_); tp = P156[lg]["tot"]
    add("no", f"{lg} T156 pooled one-sided Fisher p", tp, float("%.2g" % pv), float("%.2g" % pv) == tp, "results/t156_161.md:5-15")
    ow = round(100 * r["ordinary"], 1)
    add("no", f"{lg} T156 ordinary-word share (all words, candidate)", R156[lg]["ordinary"], ow, ow == R156[lg]["ordinary"], "results/t156_161.md:5-15")
with open(sys.argv[2], "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(["deciding", "item", "target", "recount", "result", "where"]); w.writerows(rows)
for r in rows: print(*r, sep=" | ")
print(sum(r[4] == "fail" and r[0] == "yes" for r in rows), "deciding failures")
