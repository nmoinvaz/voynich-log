"""T1697 checks: compares my counts with T1690's logged values. Args: OUT. Writes blind.csv, checks.csv."""
import sys, json, math, csv
R = sys.argv[1]
cnt = json.load(open(R + "/count.json"))
gate = json.load(open(R + "/loader_gate.json"))
fc = [json.load(open("%s/f%d/gate_forecast.json" % (R, k)))["summary"] for k in (1, 2, 3)]
ctl = json.load(open(R + "/c/gate_control.json"))["summary"]
nul = json.load(open(R + "/c/gate_null.json"))["summary"]
bth = json.load(open(R + "/c/gate_both.json"))["summary"]
fcopies = []
for k in (1, 2, 3):
    fcopies += json.load(open("%s/f%d/gate_forecast.json" % (R, k)))["copies"]
rows = []
H1 = "results/t1690/README.md"
H2 = "results/t1679/README.md"
H3 = "results/t1639/pairs.md"

def add(id_, what, deciding, target, mine, tol, ok, where, note=""):
    rows.append([id_, what, "yes" if deciding else "no", target, mine, tol, "pass" if ok else "FAIL", where, note])

def se_share(h, n, pooled=None):
    p = pooled if pooled is not None else h / n
    return math.sqrt(p * (1 - p) / n)

def count_rule(h_t, n_t, h_o, n_o, half):
    edge = h_t in (0, n_t) or h_o in (0, n_o)
    if edge:
        pb = (h_t + h_o + 1) / (n_t + n_o + 2)
        st_, so = se_share(h_t, n_t, pb), se_share(h_o, n_o, pb)
    else:
        st_, so = se_share(h_t, n_t), se_share(h_o, n_o)
    tol = 4 * math.sqrt(st_ ** 2 + so ** 2) + half
    return abs(h_t / n_t - h_o / n_o), tol

# loader
va = [g for g in gate if g["variant"] == "a"][0]
add("L1", "IT2a kept lines", 1, 3833, va["lines"], "exact", va["lines"] == 3833, H3 + ":42")
add("L2", "IT2a mid-line tokens", 1, 25726, va["tokens"], "exact", va["tokens"] == 25726, H3 + ":42")
add("L3", "pooled mid-line count of each of 41 twin words", 1, "41 equal", "%d unequal" % len(va["bad_words"]),
    "exact", not va["bad_words"], H3 + ":44-72")
add("L4", "variants b,c,c2 of loader pass T1639 counts", 0, "no", ",".join(g["variant"] for g in gate if g["pass"] and g["variant"] != "a") or "none", "-",
    not any(g["pass"] for g in gate if g["variant"] != "a"), "plan.md", "only variant (a) reproduces")
t = cnt["t1679"]
for id_, what, tv_n, tv_z, key, pr in [("T1", "cells V>=1", 177, 4.560, None, 3), ("T2", "e", 91, 3.68, "e", 2), ("T3", "i", 86, 5.49, "i", 2),
        ("T4", "Currier A", 37, 1.51, "A", 2), ("T5", "Currier B", 140, 5.37, "B", 2), ("T6", "e, A", 18, 1.61, "eA", 2),
        ("T7", "e, B", 73, 4.19, "eB", 2), ("T8", "i, A", 19, 1.41, "iA", 2), ("T9", "i, B", 67, 6.65, "iB", 2)]:
    n, m = (t["cells"], t["mean_z2"]) if key is None else tuple(t[key])
    ok = n == tv_n and round(m, pr) == tv_z
    add(id_, "T1679 " + what + " cells and mean z^2", 0, "%d / %s" % (tv_n, tv_z), "%d / %.*f" % (n, pr, m), "exact", ok,
        H2 + (":25" if key is None else ":40-60"))
add("T10", "T1679 pages with V>=1", 0, 109, t["pages"], "exact", t["pages"] == 109, H2 + ":25")
e = cnt["entered"]
add("D1", "pages entered (V>=2 both classes)", 1, 47, e["pages"], "exact", e["pages"] == 47, H1 + ":4")
add("D2", "r of e and i page scores", 1, ".301", "%.3f" % e["r"], "exact", "%.3f" % e["r"] == "0.301", H1 + ":24")
add("D3", "Currier pages entered A / B", 0, "1 / 46", "%d / %d" % (e["languages"]["A"], e["languages"]["B"]), "exact",
    (e["languages"]["A"], e["languages"]["B"]) == (1, 46), H1 + ":50-52")
# p
pt, nt = 578 / 10001, 10000
big, like = cnt["mc_big"], cnt["mc_like"]
for nm, mc in (("big", big), ("like", like)):
    se_t = math.sqrt(pt * (1 - pt) / nt)
    se_o = math.sqrt(mc["p"] * (1 - mc["p"]) / mc["n"])
    tol = 4 * math.sqrt(se_t ** 2 + se_o ** 2) + 0.00005
    d = abs(round(mc["p"], 4) - 0.0578)
    add("D4" + ("a" if nm == "big" else "b"), "p of r, own %d draws (+/- %.4f MC SE)" % (mc["n"], se_o), 1, ".0578 (SE %.4f)" % se_t,
        "%.4f (%d of %d at or above)" % (mc["p"], mc["ge"], mc["n"]), "%.4f" % tol, d <= tol, H1 + ":18")
lo = big["p"] - 4 * math.sqrt(big["p"] * (1 - big["p"]) / big["n"])
add("D5", "call: p > .05 (refuted); mine 4 SE below", 1, "> .05", "%.4f; lower bound %.4f" % (big["p"], lo), "-", lo > .05, H1 + ":18")
# gates
nf = sum(s["copies"] for s in fc); hf = sum(s["p_lt_01"] for s in fc)
d, tol = count_rule(1000, 1000, hf, nf, 0.5 / 1000)
add("D6", "forecast copies with p<.01", 1, "1000 of 1000", "%d of %d" % (hf, nf), "%.4f in share" % tol, d <= tol, H1 + ":16")
add("D6g", "forecast gate (>= 970)", 1, ">= 970", hf, "-", hf >= 970, H1 + ":16")
d, tol = count_rule(20, 20, ctl["p_lt_01"], 20, 0.5 / 20)
add("D7", "positive control copies with p<.01", 1, "20 of 20", "%d of 20" % ctl["p_lt_01"], "%.4f in share" % tol, d <= tol, H1 + ":17")
add("D7g", "control gate (>= 18)", 1, ">= 18", ctl["p_lt_01"], "-", ctl["p_lt_01"] >= 18, H1 + ":17")
# not deciding
add("N1", "sign agreement count", 0, "34 of 47", "%d of %d" % (e["sign_agree"], e["pages"]), "exact", e["sign_agree"] == 34, H1 + ":58")
sp = 0.0125; se_t = math.sqrt(sp * (1 - sp) / 10000); a = cnt["agree_mc"]
se_o = math.sqrt(a["p"] * (1 - a["p"]) / a["n"]); tol = 4 * math.sqrt(se_t ** 2 + se_o ** 2) + 0.00005
add("N2", "sign agreement p", 0, ".0125", "%.4f" % a["p"], "%.4f" % tol, abs(round(a["p"], 4) - sp) <= tol, H1 + ":60")
ea = e["exact_null_mean_agree"] / e["pages"]
add("N3", "permutation mean sign agreement (exact)", 0, "56%", "%.2f%%" % (100 * ea), "round to 56", round(100 * ea) == 56, H1 + ":59")
se_t = big["sd"] / 100
add("N4", "permutation mean r (exact mine)", 0, ".112", "%.4f" % e["exact_null_mean_r"], "%.4f" % (4 * se_t + .0005),
    abs(e["exact_null_mean_r"] - .112) <= 4 * se_t + .0005, H1 + ":25")
for nm, tv, q, key, dkey in (("95th", .311, .95, "q95", "dens_q95"), ("99th", .388, .99, "q99", "dens_q99")):
    st_ = math.sqrt(q * (1 - q) / 10000) * big[dkey]; so = math.sqrt(q * (1 - q) / big["n"]) * big[dkey]
    tol = 4 * math.sqrt(st_ ** 2 + so ** 2) + .0005
    add("N5" + nm, "permutation r %s percentile" % nm, 0, tv, "%.3f" % big[key], "%.4f" % tol, abs(big[key] - tv) <= tol, H1 + ":25")
add("N6", "permutation r largest (10,000 draws)", 0, ".541", "%.3f (10k) / %.3f (200k)" % (like["max"], big["max"]), "not judged", True, H1 + ":25", "extreme, no SE")
d, tol = count_rule(0, 20, nul["p_lt_01"], 20, .5 / 20)
add("N7", "null arm p<.01", 0, "0 of 20", "%d of 20" % nul["p_lt_01"], "%.4f in share" % tol, d <= tol, H1 + ":41")
d, tol = count_rule(125, 200, bth["p_lt_01"], bth["copies"], .5 / 200)
add("N8", "both arm p<.01", 0, "125 of 200", "%d of %d" % (bth["p_lt_01"], bth["copies"]), "%.4f in share" % tol, d <= tol, H1 + ":40")
d, tol = count_rule(166, 200, bth["p_le_05"], bth["copies"], .5 / 200)
add("N9", "both arm p<=.05", 0, "166 of 200", "%d of %d" % (bth["p_le_05"], bth["copies"]), "%.4f in share" % tol, d <= tol, H1 + ":40")
sd_b = bth["r_sd"]; tol = 4 * 1.2533 * math.sqrt(2) * sd_b / math.sqrt(200) + .0005
add("N10", "both arm median r", 0, ".391", "%.3f" % bth["r_median"], "%.4f" % tol, abs(bth["r_median"] - .391) <= tol, H1 + ":40")
rs = sorted(c["r"] for c in fcopies); med = (rs[(len(rs) - 1) // 2] + rs[len(rs) // 2]) / 2
sd_f = math.sqrt(sum((v - sum(rs) / len(rs)) ** 2 for v in rs) / (len(rs) - 1))
tol = 4 * 1.2533 * math.sqrt(2) * sd_f / math.sqrt(1000) + .0005
add("N11", "forecast copy median r", 0, ".708", "%.3f" % med, "%.4f" % tol, abs(med - .708) <= tol, H1 + ":26")
add("N12", "forecast copies lowest / highest r", 0, ".487 / .863", "%.3f / %.3f" % (rs[0], rs[-1]), "not judged", True, H1 + ":26", "extremes of 1000 draws")
add("N13", "manuscript r below every forecast copy", 0, "yes (.301 < .487)", "%s (min %.3f)" % ("yes" if e["r"] < rs[0] else "no", rs[0]), "-", e["r"] < rs[0], H1 + ":31")
nr = lambda x: "%d" % x
add("N14", "null arm median r", 0, ".049", "%.3f" % nul["r_median"], "20 draws, SE ~%.3f" % (1.2533 * nul["r_sd"] / math.sqrt(20) * math.sqrt(2) * 1), abs(nul["r_median"] - .049) <= 4 * 1.2533 * nul["r_sd"] / math.sqrt(20) * math.sqrt(2) + .0005, H1 + ":41")
hdr = ["id", "value", "deciding", "target", "mine", "tolerance", "result", "target_where", "note"]
with open(R + "/blind.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(hdr)
    for r_ in rows:
        if r_[2] == "yes": w.writerow(r_)
with open(R + "/checks.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(hdr)
    for r_ in rows: w.writerow(r_)
for r_ in rows: print(" | ".join(str(c) for c in r_[:7]))
print("FAIL rows:", [r_[0] for r_ in rows if r_[6] == "FAIL"])
