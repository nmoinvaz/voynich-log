"""T1692: compare the recount with T1678's logged values. Usage: t1692_report.py <WORK> <RESULTS>

Reads cells_*.json, null_*.json, plant_*.json from WORK. Writes blind.csv, checks.csv and summary.json
into RESULTS. Tolerances follow results/t1692/plan.md.
"""
import csv, json, math, statistics, sys
from pathlib import Path

WORK, RES = Path(sys.argv[1]), Path(sys.argv[2])
R78 = "results/t1678/README.md"
R71 = "results/t1671/README.md"
R63 = "results/t1663/README.md"
GROUPS = ["all", "ch/sh", "o/qo", "t/k", "A", "B", "first", "later"]
# (file, group) -> (cells, mean z2, p) as printed in results/t1678/README.md lines 51-58
GT = {
    "all": (532, "1.277", ".0001", 596, "1.271", ".0001", 51),
    "ch/sh": (149, "1.115", ".159", 187, "1.286", ".0032", 52),
    "o/qo": (211, "1.365", ".0005", 241, "1.256", ".0026", 53),
    "t/k": (172, "1.310", ".0023", 168, "1.278", ".0052", 54),
    "A": (28, "1.467", ".057", 29, "1.307", ".132", 55),
    "B": (504, "1.267", ".0001", 567, "1.270", ".0001", 56),
    "first": (86, "1.224", ".057", 85, "1.358", ".0079", 57),
    "later": (446, "1.288", ".0001", 511, "1.257", ".0001", 58),
}
rows = []


def half(s):
    d = len(s.split(".")[1]) if "." in s else 0
    return 0.5 * 10 ** (-d)


def add(file, qty, target, src, mine, tol, deciding, kind, note=""):
    if kind == "exact":
        ok = (mine == target) if not isinstance(mine, float) else (f"{mine:.3f}" == target)
    else:
        ok = abs(float(mine) - float(target)) <= tol
    rows.append(dict(file=file, quantity=qty, target=target, target_at=src, mine=mine if not isinstance(mine, float) else round(mine, 6),
                     tolerance=round(tol, 6) if tol is not None else "", deciding="yes" if deciding else "no",
                     result="pass" if ok else "FAIL", kind=kind, note=note))


def sd(v):
    return statistics.pstdev(v)


def pooled_se(ht, ho, nt, no):
    pb = (ht + ho + 1) / (nt + no + 2)
    return math.sqrt(pb * (1 - pb) / nt), math.sqrt(pb * (1 - pb) / no)


C = {f: json.loads((WORK / f"cells_{f}.json").read_text()) for f in ("IT2a", "GC2a")}
N = {f: json.loads((WORK / f"null_{f}.json").read_text()) for f in ("IT2a", "GC2a")}
P = {f: json.loads((WORK / f"plant_{f}.json").read_text()) for f in ("IT2a", "GC2a")}
summary = {}

# exact counts
EX = {
    "IT2a": [("paragraphs", "paragraphs", 772, R71 + ":21", True), ("pages_ge2_paras", "pages with 2+ paragraphs", 164, R71 + ":22", False),
             ("cells", "paragraph x pair cells", 532, R78 + ":41", True), ("cell_pages", "pages holding cells", 62, R78 + ":42", True),
             ("cell_paras", "paragraphs holding cells", 289, R78 + ":43", True), ("cell_memberships", "twin memberships in cells", 6940, R78 + ":44", True),
             ("memberships", "twin memberships in strata", 14092, R78 + ":45", True), ("twin_tokens", "mid-line twin tokens", 9642, R63 + ":83", True),
             ("twin_tokens_two_pairs", "twin tokens in two pairs", 4450, R63 + ":83", True)],
    "GC2a": [("paragraphs", "paragraphs", 775, R71 + ":21", False), ("pages_ge2_paras", "pages with 2+ paragraphs", 159, R71 + ":22", False),
             ("cells", "paragraph x pair cells", 596, R78 + ":41", True), ("cell_pages", "pages holding cells", 62, R78 + ":42", False),
             ("cell_paras", "paragraphs holding cells", 318, R78 + ":43", False), ("cell_memberships", "twin memberships in cells", 7238, R78 + ":44", False),
             ("memberships", "twin memberships in strata", 14697, R78 + ":45", False)],
}
for f, lst in EX.items():
    for key, label, tgt, src, dec in lst:
        add(f, label, tgt, src, C[f][key], None, dec, "exact")
for f, vals in {"IT2a": (29, 16, 18, 1044), "GC2a": (24, 10, 16, 716)}.items():
    v2 = C[f]["v2"]
    for (k, ln), t in zip((("cells", 23), ("pages", 24), ("paras", 25), ("memberships", 27)), vals):
        add(f, f"T1671 cells at V>=2: {k}", t, f"{R71}:{ln}", v2[k], None, False, "exact")
for f in ("IT2a", "GC2a"):
    for k, t in zip(("ch/sh", "o/qo", "t/k"), (19, 23, 25)):
        add(f, f"twins {k}", t, R63 + ":plan (19, 23, 25)", C[f]["twin_counts"][k], None, f == "IT2a", "exact")

# group rows: exact cells and mean z2
for g, (ci, zi, pi_, cg, zg, pg, ln) in GT.items():
    for f, (cc, zz) in (("IT2a", (ci, zi)), ("GC2a", (cg, zg))):
        dec = (g == "all")
        add(f, f"{g}: cells", cc, f"{R78}:{ln}", C[f]["group_cells"][g], None, dec, "exact")
        add(f, f"{g}: mean z2", zz, f"{R78}:{ln}", float(C[f]["group_obs"][g]), None, dec, "exact")

# null, planted
for f in ("IT2a", "GC2a"):
    names = N[f]["groups"]
    st = N[f]["stats"]
    n = len(st)
    col = {g: sorted(r[names.index(g)] for r in st) for g in names}
    allv = col["all"]
    q99 = allv[9899]
    med = statistics.median(allv)
    big = allv[-1]
    se_q = math.sqrt(.01 * .99 / n) / (.01 / (allv[9949] - allv[9849]))
    se_med = 1.2533 * sd(allv) / math.sqrt(n)
    se_big = 1.28 * (allv[9989] - allv[9899]) / math.log(10)
    fore = sorted(P[f]["forecast"])
    pl_sd = sd(fore)
    col_idx = {g: names.index(g) for g in names}
    obs = {g: C[f]["group_obs"][g] for g in names}
    # p per group
    hits = {g: sum(1 for r in st if r[col_idx[g]] >= obs[g] - 1e-9) for g in names}
    pval = {g: (1 + hits[g]) / (n + 1) for g in names}
    tgt = {"IT2a": dict(q99=("1.140", 24), med=("0.999", 23), big=("1.216", 25), lo=("1.102", 26), pm=("1.337", 27), hi=("1.565", 28)),
           "GC2a": dict(q99=("1.130", 24), med=("0.999", 23), big=("1.231", 25), lo=("1.111", 26), pm=("1.317", 27), hi=("1.546", 28))}[f]
    # null summary rows
    for key, label, val, se in (("q99", "null 99th percentile", q99, se_q), ("med", "null median", med, se_med), ("big", "null largest", big, se_big)):
        t, ln = tgt[key]
        add(f, label, t, f"{R78}:{ln}", val, 4 * math.sqrt(2) * se + half(t), key == "q99" and f == "IT2a", "draw", f"SE {se:.5f} each")
    for key, label, val, se in (("lo", "planted lowest", fore[0], .4 * pl_sd), ("pm", "planted median", statistics.median(fore), 1.2533 * pl_sd / math.sqrt(len(fore))),
                                ("hi", "planted highest", fore[-1], .4 * pl_sd)):
        t, ln = tgt[key]
        add(f, label, t, f"{R78}:{ln}", val, 4 * math.sqrt(2) * se + half(t), False, "draw", f"SE {se:.5f} each")
    # counts above q99 (own null)
    def count(v):
        return sum(1 for x in v if x > q99)
    cf, cc, ca = count(P[f]["forecast"]), count(P[f]["control"]), count(P[f]["arm"])
    tg = {"IT2a": (996, 20, 2), "GC2a": (997, 20, 1)}[f]
    for label, mine, t, nn, ln in (("forecast above null 99th (of 1,000)", cf, tg[0], 1000, 20), ("positive control above null 99th (of 20)", cc, tg[1], 20, 21),
                                   ("unplanted arm above null 99th (of 20)", ca, tg[2], 20, 22)):
        st_, so = t / nn, mine / nn
        if t in (0, nn) or mine in (0, nn):
            set_, seo = pooled_se(t, mine, nn, nn)
        else:
            set_, seo = math.sqrt(st_ * (1 - st_) / nn), math.sqrt(so * (1 - so) / nn)
        tol = 4 * math.sqrt(set_ ** 2 + seo ** 2) * nn + 0.5
        add(f, label, t, f"{R78}:{ln}", mine, tol, f == "IT2a", "draw", "pooled SE" if (t in (0, nn) or mine in (0, nn)) else "binomial SE")
    add(f, "gate forecast >= 970", "pass", f"{R78}:12", "pass" if cf >= 970 else "fail", None, f == "IT2a", "exact")
    add(f, "gate control >= 18", "pass", f"{R78}:13", "pass" if cc >= 18 else "fail", None, f == "IT2a", "exact")
    # p per group
    for g in names:
        if g not in GT:
            continue
        ptxt = GT[g][2] if f == "IT2a" else GT[g][5]
        ln = GT[g][6]
        ht = max(0, round(float(ptxt) * (n + 1)) - 1)
        ho = hits[g]
        if ht == 0 or ho == 0:
            set_, seo = pooled_se(ht, ho, n, n)
        else:
            set_ = math.sqrt(float(ptxt) * (1 - float(ptxt)) / (n + 1)); seo = math.sqrt(pval[g] * (1 - pval[g]) / (n + 1))
        tol = 4 * math.sqrt(set_ ** 2 + seo ** 2) + half(ptxt)
        add(f, f"{g}: p", ptxt, f"{R78}:{ln}", pval[g], tol, g == "all", "draw", f"hits {ho} of {n}; target hits {ht}; " + ("pooled" if ht == 0 or ho == 0 else "binomial"))
    call = "supported" if pval["all"] < .01 else ("refuted" if pval["all"] > .05 else "mixed")
    if cf < 970 or cc < 18:
        call = "control-failed"
    if f == "IT2a":
        add(f, "call", "supported", f"{R78}:3", call, None, True, "exact")
    summary[f] = dict(null_q99=q99, null_median=med, null_largest=big, se_q99=se_q, observed=C[f]["observed"], p=pval["all"],
                      forecast=cf, control=cc, arm=ca, planted=(fore[0], statistics.median(fore), fore[-1]),
                      call=call, group_p=pval)

keys = ["file", "quantity", "target", "target_at", "mine", "tolerance", "deciding", "result", "kind", "note"]
RES.mkdir(parents=True, exist_ok=True)
with open(RES / "checks.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=keys, extrasaction="ignore", lineterminator="\n"); w.writeheader(); w.writerows(rows)
with open(RES / "blind.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=keys, extrasaction="ignore", lineterminator="\n"); w.writeheader()
    w.writerows(r for r in rows if r["deciding"] == "yes")
(RES / "summary.json").write_text(json.dumps(summary, indent=1, sort_keys=True) + "\n")
fails = [r for r in rows if r["result"] == "FAIL"]
print(len(rows), "checks;", len(fails), "fail;", sum(1 for r in rows if r["deciding"] == "yes" and r["result"] == "FAIL"), "deciding fail")
for r in fails:
    print(r["file"], r["quantity"], r["target"], r["target_at"], r["mine"], r["tolerance"])
