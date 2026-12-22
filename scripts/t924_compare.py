"""T924: compare the recount (results/t924/variants.csv, mc_*_V4.csv) with the filed T879 numbers -> checks.csv."""
import csv
import math
import os

R = os.path.expanduser("~/w527/results")
CELLS = ["ZL3b-A", "ZL3b-B", "IT2a-A", "IT2a-B"]
rd = {r["cell"]: r for r in csv.DictReader(open(R + "/t879/reader.csv"))}
sc = {r["cell"]: r for r in csv.DictReader(open(R + "/t879/scores.csv")) if r["arm"] == "L"}
sd = {r["cell"]: r for r in csv.DictReader(open(R + "/t879/nullsd.csv"))}
bs = {}
for r in csv.DictReader(open(R + "/t879/beside.csv")):
    bs[(r["variant"], r["text"])] = r
var = {(r["variant"], r["cell"]): r for r in csv.DictReader(open(R + "/t924/variants.csv"))}
mc = {c: next(csv.DictReader(open(f"{R}/t924/mc_{c}_V4.csv"))) for c in CELLS}

def lines_of(path, keyf):
    out = {}
    with open(R + "/" + path) as fh:
        for n, r in enumerate(csv.DictReader(fh), start=2):
            out[keyf(r)] = f"results/{path}:{n}"
    return out


LN_RD = lines_of("t879/reader.csv", lambda r: r["cell"])
LN_SC = lines_of("t879/scores.csv", lambda r: (r["cell"], r["arm"]))
LN_SD = lines_of("t879/nullsd.csv", lambda r: r["cell"])
LN_BS = lines_of("t879/beside.csv", lambda r: (r["variant"], r["text"]))
rows = []


def add(cid, case, cell, mine, filed, ok, where, decisive):
    rows.append(dict(check=cid, case=case, cell=cell, recount=mine, filed=filed, pass_="pass" if ok else "FAIL",
                     filed_at=where, decisive=decisive))


for i, c in enumerate(CELLS):
    v = var[("V4", c)]
    line_rd = 2 + sorted(rd).index(c) if False else None
    for L in (2, 3, 4, 5):
        add("C1", f"pairs lag {L}", c, v[f"pairs_lag{L}"], rd[c][f"pairs_lag{L}"], v[f"pairs_lag{L}"] == rd[c][f"pairs_lag{L}"], LN_RD[c], "yes")
    tot = int(v["pooled_pairs"])
    add("C1", "pooled pairs", c, tot, sc[c]["pairs"], str(tot) == sc[c]["pairs"], LN_SC[(c, "L")], "yes")
    d = float(mc[c]["d25"])
    add("C2", "pooled d25 to 4 decimals", c, f"{d:.4f}", sc[c]["delta"], f"{d:.4f}" == sc[c]["delta"], LN_SC[(c, "L")], "yes")
    pp = float(mc[c]["p_pos"])
    pf = float(sc[c]["p_pos"])
    se = math.sqrt(max(pf, 1e-4) * (1 - pf) / 10000)
    add("C3", "p_pos at or under .0025 and within 3 se", c, f"{pp:.5f}", sc[c]["p_pos"], pp <= 0.0025 and abs(pp - pf) <= 3 * se + 1e-4, LN_SC[(c, "L")], "yes")
    call = "reaches" if d >= 0.02 and pp <= 0.0025 else "not reaches"
    add("C4", "cell call", c, call, sc[c]["call"], call == sc[c]["call"], LN_SC[(c, "L")], "yes")
    for k in ("tokens", "types", "pages", "lines"):
        add("C5", k, c, v[k], rd[c][k], v[k] == rd[c][k], LN_RD[c], "no")
    s_mine, s_f = float(mc[c]["null_sd"]), float(sd[c]["lags2-5_sd"])
    add("C6", "null sd (3 sig. figs, Monte Carlo)", c, f"{s_mine:.5f}", f"{s_f:.5f}", abs(s_mine - s_f) / s_f < 0.03, LN_SD[c], "no")
    hi, hif = float(mc[c]["boot_hi"]), float(sc[c]["upper_97.5"])
    add("C7", "bootstrap upper 97.5% (Monte Carlo, within .001)", c, f"{hi:.4f}", f"{hif:.4f}", abs(hi - hif) <= 0.001, LN_SC[(c, "L")], "no")
    for L in (2, 3, 4, 5):
        dl = float(v[f"d_lag{L}"])
        bf = float(bs[(f"lag {L}", c)]["delta"])
        add("C8", f"single-lag d, lag {L}", c, f"{dl:.4f}", f"{bf:.4f}", abs(dl - bf) < 5e-5 + 1e-9, LN_BS[(f"lag {L}", c)], "no")

ds = [float(mc[c]["d25"]) for c in CELLS]
his = [float(mc[c]["boot_hi"]) for c in CELLS]
pr = [int(var[("V4", c)]["pooled_pairs"]) for c in CELLS]
add("C9", "pooled pairs within 23,000 to 58,000", "all", f"{min(pr)}..{max(pr)}", "23,000 to 58,000", min(pr) >= 23000 and max(pr) <= 58000, "results/t879/README.md:24", "no")
add("C9", "pooled d within +.031 to +.036", "all", f"{min(ds):.4f}..{max(ds):.4f}", "+.031 to +.036", min(ds) >= 0.0305 and max(ds) <= 0.0365, "results/t879/README.md:3", "no")
add("C9", "upper bounds within +.042 to +.051", "all", f"{min(his):.4f}..{max(his):.4f}", "+.042 to +.051", min(his) >= 0.0415 and max(his) <= 0.0515, "results/t879/README.md:3", "no")
lagds = [float(var[("V4", c)][f"d_lag{L}"]) for c in CELLS for L in (2, 3, 4, 5)]
add("C9", "single-lag d within +.020 to +.052", "all", f"{min(lagds):.4f}..{max(lagds):.4f}", "+.020 to +.052", min(lagds) >= 0.0195 and max(lagds) <= 0.0525, "results/t879/README.md:66", "no")
add("C4", "V3 supported (all four reach)", "all", "supported" if all(r["recount"] == "reaches" for r in rows if r["check"] == "C4" and r["cell"] != "all") else "no", "supported", all(r["pass_"] == "pass" for r in rows if r["check"] == "C4" and r["cell"] != "all"), "results/t879/scores.csv:10-13", "yes")

with open(R + "/t924/checks.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
for k in ("C1", "C2", "C3", "C4", "C5", "C6", "C7", "C8", "C9"):
    rs = [r for r in rows if r["check"] == k]
    print(k, len(rs), sum(r["pass_"] == "pass" for r in rs), [(r["cell"], r["case"], r["recount"], r["filed"]) for r in rs if r["pass_"] != "pass"])
