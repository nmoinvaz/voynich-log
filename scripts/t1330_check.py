"""T1330 checks: compare the recount (pass 2 reading) with T702's report. usage: t1330_check.py REPO_ROOT OUT_DIR"""
import csv
import json
import math
import os
import re
import sys

sys.dont_write_bytecode = True
root, out = sys.argv[1], sys.argv[2]
REPORT = "results/t702/t702.md"
lines = open(os.path.join(root, REPORT), encoding="utf-8").read().split("\n")
own = {n: list(csv.DictReader(open(os.path.join(out, "pass2", "tables_%s.csv" % n)))) for n in ("ZL3b-n", "IT2a-n")}
summ = json.load(open(os.path.join(out, "pass2", "summary.json")))
draws = json.load(open(os.path.join(out, "pass2_draws", "draws.json")))
SEC = {"ZL3b": "ZL3b-n", "IT2a": "IT2a-n"}
T = {}      # target values: (corpus, kind, key) -> (values, line number)
sec = sub = None
for i, ln in enumerate(lines, 1):
    if ln.startswith("## "):
        sec = ln[3:].strip(); sub = None
        continue
    if ln.startswith("### "):
        sub = ln[4:].strip(); continue
    if sec not in SEC or not ln.startswith("|"):
        continue
    c = [x.strip() for x in ln.strip("|").split("|")]
    if sub is None and c[0] in ("horizontal", "junction"):
        T[(sec, "rho", c[0])] = (c[1:], i)
    elif sub == "The seven pairs, horizontal" and ">" in c[0]:
        T[(sec, "seven", c[0])] = (c[1:], i)
    elif sub and sub.startswith("Every pair") and ">" in c[0]:
        T[(sec, "every", c[0])] = (c[1:], i)
    elif sec and ln.startswith("Eligible"):
        pass
elig = {}
for i, ln in enumerate(lines, 1):
    m = re.match(r"Eligible pairs .*: vertical (\d+), horizontal (\d+), junction (\d+); in both vertical and horizontal (\d+), in both vertical and junction (\d+)\. Pages (\d+)\.", ln)
    if m:
        elig[len(elig)] = (list(map(int, m.groups())), i)

rows = []


def add(cid, corpus, item, target, mine, tol, ok, line, deciding, note=""):
    rows.append(dict(id=cid, corpus=corpus, item=item, target=target, own=mine, tolerance=tol,
                     match="yes" if ok else "NO", deciding=deciding,
                     where="%s:%d" % (REPORT, line) if line else "", note=note))


def num(s):
    return None if s == "-" else float(s)


for ci, (sname, corp) in enumerate(SEC.items()):
    e, line = elig[ci]
    es = summ[corp]
    mine = [es["elig"]["v"], es["elig"]["h"], es["elig"]["j"], es["elig"]["vh"], es["elig"]["vj"], es["pages"]]
    for nm, a, b in zip(["vertical", "horizontal", "junction", "both_vh", "both_vj", "pages"], e, mine):
        add("elig", sname, nm, a, b, "exact", a == b, line, "yes")
    tab = {r["pair"]: r for r in own[corp]}
    for pair, (vals, line) in ((k[2], v) for k, v in T.items() if k[0] == sname and k[1] == "every"):
        r = tab[pair]
        vo, ve, vl, ho, he, hl, jo, je, jl = vals
        for nm, tv, mv, kind in (("V_obs", vo, r["V_obs"], "c"), ("V_exp", ve, r["V_exp"], "e"), ("H_obs", ho, r["H_obs"], "c"),
                                 ("H_exp", he, r["H_exp"], "e"), ("J_obs", jo, r["J_obs"], "c"), ("J_exp", je, r["J_exp"], "e")):
            if tv == "-":
                add("table", sname, pair + " " + nm, "-", mv, "not tabled", True, line, "no")
                continue
            t, m = float(tv), float(mv)
            ok = (t == m) if kind == "c" else abs(t - m) <= 0.05 + 1e-9
            add("table", sname, pair + " " + nm, tv, ("%d" % m) if kind == "c" else "%.4f" % m, "exact" if kind == "c" else "0.05", ok, line,
                "yes" if pair.replace(">", "") in ["".join(p) for p in ["yo", "yd", "oq", "dq", "sq", "qch", "qsh"]] else "no")
        for nm, tv, o, e_ in (("V_logOE", vl, r["V_obs"], r["V_exp"]), ("H_logOE", hl, r["H_obs"], r["H_exp"]), ("J_logOE", jl, r["J_obs"], r["J_exp"])):
            if tv == "-":
                continue
            lg = math.log(float(o) / float(e_))
            add("table", sname, pair + " " + nm, tv, "%.4f" % lg, "0.005", abs(float(tv) - lg) <= 0.005 + 1e-9, line, "no")
    for key in ("horizontal", "junction"):
        vals, line = T[(sname, "rho", key)]
        k = "rho_h" if key == "horizontal" else "rho_j"
        add("rho", sname, key + " rho", vals[1], "%.4f" % es[k], "0.0005", abs(float(vals[1]) - es[k]) <= 0.0005 + 1e-9, line, "yes")
        add("rho", sname, key + " pairs", vals[0], es["n_h" if key == "horizontal" else "n_j"], "exact", int(vals[0]) == es["n_h" if key == "horizontal" else "n_j"], line, "yes")
        b = draws[corp]["boot"]["h" if key == "horizontal" else "j"]
        for nm, tv, mv, se in (("lower", vals[2], b["lo"], b["lo_se"]), ("upper", vals[3], b["hi"], b["hi_se"])):
            se_t = se * math.sqrt(20000 / 2000)
            tol = 4 * math.sqrt(se_t ** 2 + se ** 2) + 0.0005
            add("interval", sname, key + " " + nm, tv, "%.4f" % mv, "%.4f (SE_o %.4f, SE_t %.4f)" % (tol, se, se_t), abs(float(tv) - mv) <= tol + 1e-9, line, "yes")
    n_hit = 0
    for p in ("y>o", "y>d", "o>q", "d>q", "s>q", "q>ch", "q>sh"):
        vals, line = T[(sname, "seven", p)]
        r = tab[p]
        ho, he = float(r["H_obs"]), float(r["H_exp"])
        add("seven", sname, p + " H_obs", vals[0], int(ho), "exact", float(vals[0]) == ho, line, "yes")
        add("seven", sname, p + " H_exp", vals[1], "%.4f" % he, "0.05", abs(float(vals[1]) - he) <= 0.05 + 1e-9, line, "yes")
        add("seven", sname, p + " H_O/E", vals[2], "%.4f" % (ho / he), "0.005", abs(float(vals[2]) - ho / he) <= 0.005 + 1e-9, line, "yes")
        d = draws[corp]["seven"][p]
        se_o = d["se"]
        se_t = se_o * math.sqrt(draws[corp]["p_draws"] / 10000)
        tol = 4 * math.sqrt(se_t ** 2 + se_o ** 2) + 0.00005
        add("seven", sname, p + " raw p", vals[3], "%.5f" % d["p"], "%.5f (SE_o %.5f, SE_t %.5f)" % (tol, se_o, se_t), abs(float(vals[3]) - d["p"]) <= tol + 1e-9, line, "yes")
        if ho / he > 1 and d["p"] < .05:
            n_hit += 1
    # calls
    zl_call = None
    b = draws[corp]["boot"]["h"]
    lo, hi = b["lo"], b["hi"]
    call = "line-like" if (lo > .3 and n_hit >= 5) else "unlike" if (lo <= 0 <= hi and n_hit <= 2) else "mixed"
    want = {"ZL3b": "mixed", "IT2a": "unlike"}[sname]
    add("call", sname, "verdict call", want, call, "equal", call == want, 0, "yes")
    add("call", sname, "pairs with O/E>1 and p<.05", 1, n_hit, "equal", n_hit == 1, 0, "yes")

# F783 claims
z = {r["pair"]: r for r in own["ZL3b-n"]}
def oe(r, k): return float(r[k + "_obs"]) / float(r[k + "_exp"])
for pair, h_claim, v_claim in (("o>q", .88, 1.39), ("d>q", .67, 1.36), ("s>q", .34, 1.26), ("y>o", 1.00, None), ("y>d", 1.12, None), ("sh>q", 1.95, None)):
    add("F783", "ZL3b", pair + " horizontal O/E", h_claim, "%.3f" % oe(z[pair], "H"), "0.005", abs(oe(z[pair], "H") - h_claim) <= 0.005 + 1e-9, 0, "yes")
    if v_claim:
        add("F783", "ZL3b", pair + " vertical O/E", v_claim, "%.3f" % oe(z[pair], "V"), "0.005", abs(oe(z[pair], "V") - v_claim) <= 0.005 + 1e-9, 0, "yes")
add("F783", "ZL3b", "sh>q vertical obs vs exp", "31 vs 31.6", "%s vs %.1f" % (z["sh>q"]["V_obs"], float(z["sh>q"]["V_exp"])), "exact/0.05",
    z["sh>q"]["V_obs"] == "31" and abs(float(z["sh>q"]["V_exp"]) - 31.6) <= .05 + 1e-9, 0, "yes")
with open(os.path.join(out, "checks.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
bad = [r for r in rows if r["match"] == "NO"]
print("checks", len(rows), "failing", len(bad), "deciding failing", sum(1 for r in bad if r["deciding"] == "yes"))
for r in bad[:40]:
    print(r)
