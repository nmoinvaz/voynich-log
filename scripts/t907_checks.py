"""T907: compare the recount (results/t907/work/*.json) with results/t889/result.csv -> checks.csv.
Usage: t907_checks.py ROOT"""
import csv, json, sys, math
root = sys.argv[1]
ref = {(r["reading"], r["arm"]): r for r in csv.DictReader(open(f"{root}/results/t889/result.csv"))}
cnt = json.load(open(f"{root}/results/t907/work/counts.json"))
arms = json.load(open(f"{root}/results/t907/work/arms.json"))
rows = []
def add(reading, arm, quantity, mine, theirs, kind, tol=None, decisive=True):
    mine, theirs = float(mine), float(theirs)
    if kind == "exact": ok = mine == theirs
    elif kind == "1dec": ok = round(mine, 1) == round(theirs, 1)
    else: ok = abs(mine - theirs) <= tol
    rows.append(dict(reading=reading, arm=arm, quantity=quantity, recount=f"{mine:.6g}", t889=f"{theirs:.6g}",
                     rule=kind if tol is None else f"|d|<={tol:.5f}", pass_=ok, decisive=decisive))
def mc(p, n1=100000, n2=8000000):
    p = max(p, 1e-6)
    return 3 * math.sqrt(p * (1 - p) / n1) + 3 * math.sqrt(p * (1 - p) / n2)
for rd in ("ZL3b", "IT2a"):
    c, r = cnt[rd], ref[(rd, "primary")]
    n1, n2 = c["null_seed907"], c["null_seed9071"]
    pm = lambda k: (n1[k] + n2[k]) / 2
    add(rd, "primary", "n heads", c["n"], r["n"], "exact")
    add(rd, "primary", "m line-2 openers", c["m"], r["m"], "exact")
    add(rd, "primary", "S", c["S"], r["S"], "exact")
    add(rd, "primary", "E_S", c["ES"], r["expected"], "1dec")
    add(rd, "primary", "L", c["L"], r["L"], "exact")
    add(rd, "primary", "E_L", c["EL"], r["expected_L"], "1dec")
    add(rd, "primary", "D", c["D"], r["D"], "1dec")
    add(rd, "primary", "p_high (S)", pm("p_high_plus1"), r["p_high"], "mc", mc(float(r["p_high"])))
    add(rd, "primary", "p_low (S)", pm("p_low_plus1"), r["p_low"], "mc", mc(1 - float(r["p_low"])))
    add(rd, "primary", "p_D", pm("p_D_plus1"), r["p_D"], "mc", mc(float(r["p_D"])))
    add(rd, "primary", "seed agreement p_high (two seeds, 4M each)", abs(n1["p_high"] - n2["p_high"]), 0, "mc", 3 * math.sqrt(2 * pm("p_high") / 4e6), False)
    for arm, key in (("one_unit_key", "one_unit_key"), ("line2_second_word_placebo", "line2_second_word_placebo")):
        a, r = arms[f"{rd}|{key}"], ref[(rd, arm)]
        add(rd, arm, "S", a["S"], r["S"], "exact", decisive=False)
        add(rd, arm, "E_S", a["ES"], r["expected"], "1dec", decisive=False)
        add(rd, arm, "L", a["L"], r["L"], "exact", decisive=False)
        add(rd, arm, "E_L", a["EL"], r["expected_L"], "1dec", decisive=False)
        add(rd, arm, "D", a["D"], r["D"], "1dec", decisive=False)
        add(rd, arm, "p_high (1M draws)", a["p_high_plus1"], r["p_high"], "mc", mc(float(r["p_high"]), 1e5, 1e6), False)
        add(rd, arm, "p_D (1M draws)", a["p_D_plus1"], r["p_D"], "mc", mc(float(r["p_D"]), 1e5, 1e6), False)
    h, r = arms[f"{rd}|herbal_A_page_heads"], ref[(rd, "herbal_A_page_heads")]
    add(rd, "herbal_A_page_heads", "n", h["n"], r["n"], "exact", decisive=False)
    add(rd, "herbal_A_page_heads", "S", h["S"], r["S"], "exact", decisive=False)
    add(rd, "herbal_A_page_heads", "E_S", h["ES"], r["expected"], "1dec", decisive=False)
pb = {"ZL3b": (24, 3, 2.091), "IT2a": (24, 3, 1.971)}
for rd, (pairs, mt, ex) in pb.items():
    add(rd, "page_breaks", "pairs", cnt[rd]["pairs_page_break"], pairs, "exact", decisive=False)
    add(rd, "page_breaks", "matches", cnt[rd]["match_page_break"], mt, "exact", decisive=False)
with open(f"{root}/results/t907/checks.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=["reading", "arm", "quantity", "recount", "t889", "rule", "pass_", "decisive"]); w.writeheader(); w.writerows(rows)
for r in rows: print(r["reading"], r["arm"], r["quantity"], r["recount"], r["t889"], r["pass_"])
print("decisive fail:", sum(not r["pass_"] for r in rows if r["decisive"]), "any fail:", sum(not r["pass_"] for r in rows))
