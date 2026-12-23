"""T1165: compare the recount (t1165_recount.py output) with T575's README values under plan.md's tolerances.
Usage: t1165_compare.py RUNDIR OUTDIR   (RUNDIR holds layout/judged/explore/reps/toggles .json)"""
import csv, json, math, sys
from pathlib import Path

T575 = {
    "a": dict(mean=-0.0000, p5=-0.0048, p50=0.0004, p95=0.0051, min=-0.0063, max=0.0055, n05=1, n01=1),
    "b": dict(mean=0.0116, p5=0.0043, p50=0.0122, p95=0.0175, min=0.0041, max=0.0184, n05=12, n01=9),
    "b2": dict(mean=0.0116, p5=0.0034, p50=0.0113, p95=0.0212, min=0.0013, max=0.0239, n05=13, n01=10),
}
SECT = {"H": (32, 29, 140, .1995, .1970, .0025, .2907), "B": (19, 61, 426, .1930, .1770, .0161, .0996),
        "S": (23, 163, 224, .1945, .1880, .0064, .0856), "T": (5, 20, 105, .2219, .1966, .0253, .0241),
        "C": (3, 8, 18, .2729, .2108, .0622, .0448)}


def pct(xs, q):
    v = sorted(xs); k = (len(v) - 1) * q; f = int(k)
    return v[f] + (v[min(f + 1, len(v) - 1)] - v[f]) * (k - f)


def sd(xs):
    m = sum(xs) / len(xs); return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))


def stats(effs):
    return dict(mean=sum(effs) / len(effs), p5=pct(effs, .05), p50=pct(effs, .5), p95=pct(effs, .95), min=min(effs), max=max(effs))


def line_of(path, needle):
    for i, ln in enumerate(open(path, encoding="utf-8"), 1):
        if needle in ln: return i
    return 1


def main():
    run, out = Path(sys.argv[1]), Path(sys.argv[2])
    L = json.load(open(run / "layout.json")); J = json.load(open(run / "judged.json"))["arms"]
    E = json.load(open(run / "explore.json"))["arms"]; R = json.load(open(run / "reps.json"))["reps"]
    TG = json.load(open(run / "toggles.json"))["toggles"]
    rel = lambda f: (Path("results/t1165") / run.name / f).as_posix()
    rows = []
    def add(cid, what, t, mine, tol, ok, loc, note=""):
        rows.append([cid, what, t, mine, tol, "pass" if ok else "FAIL", loc, note])
    lo, vo = L["layout"], L["voynich"]
    for k, t in [("pages", 82), ("paragraphs", 478), ("tokens", 22996), ("max", 368), ("chapters", 1189), ("books", 66), ("verses", 31211)]:
        add("E-" + k, "exact: " + k, t, lo[k], 0, lo[k] == t, rel("layout.json") + ":" + str(line_of(run / "layout.json", '"%s"' % k)))
    add("E-median", "exact: paragraph median (reported as 38)", 38, lo["median"], 0, round(lo["median"]) == 38 or lo["median"] == 38,
        rel("layout.json") + ":" + str(line_of(run / "layout.json", '"median"')), "mean of the two middle sizes is 37.5; 38 is the upper middle")
    add("E-parse", "exact: first 60,000 words equal file-order parse", "True", lo["parse_ok"], 0, lo["parse_ok"] is True, rel("layout.json") + ":1")
    for k, t in [("across", 281), ("within", 913)]:
        add("E-V" + k, "exact: Voynich B " + k + " pairs", t, vo[k], 0, vo[k] == t, rel("layout.json") + ":" + str(line_of(run / "layout.json", '"voynich"')))
    for k, t in [("m", .1988), ("o", .1857), ("diff", .0132)]:
        add("E-V" + k, "exact: Voynich B " + {"m": "JSD across", "o": "JSD within", "diff": "effect"}[k], "%+.4f" % t if k == "diff" else "%.4f" % t,
            "%.4f" % vo[k], 0, round(vo[k], 4) == t, rel("layout.json") + ":" + str(line_of(run / "layout.json", '"voynich"')))
    se = math.sqrt(vo["p"] * (1 - vo["p"]) / 10000)
    add("D-Vp", "Voynich B p (10,000 draws)", .0023, "%.4f" % vo["p"], "3 SE = %.4f" % (3 * se), abs(round(vo["p"], 4) - .0023) <= 3 * se, rel("layout.json") + ":" + str(line_of(run / "layout.json", '"hit"')))
    a0 = J["a"][0]
    add("E-a0pairs", "exact: seed 0 of (a), across/within", "303/1209", "%d/%d" % (a0["across"], a0["within"]), 0, (a0["across"], a0["within"]) == (303, 1209), rel("judged.json") + ":" + str(line_of(run / "judged.json", '"arm": "a"')))
    add("E-a0eff", "exact: seed 0 of (a), effect", "+.0014", "%+.4f" % a0["diff"], 0, round(a0["diff"], 4) == .0014, rel("judged.json") + ":" + str(line_of(run / "judged.json", '"arm": "a"')))
    se = math.sqrt(a0["p"] * (1 - a0["p"]) / 10000)
    add("D-a0p", "seed 0 of (a), p", .3255, "%.4f" % a0["p"], "3 SE = %.4f" % (3 * se), abs(round(a0["p"], 4) - .3255) <= 3 * se, rel("judged.json") + ":" + str(line_of(run / "judged.json", '"arm": "a"')))
    summ = {}
    for arm in ("a", "b"):
        eff = [r["diff"] for r in J[arm]]; st = stats(eff); ps = [r["p"] for r in J[arm]]
        st["n05"] = sum(p < .05 for p in ps); st["n01"] = sum(p < .01 for p in ps); summ[arm] = st
        reps = [stats(r) for r in R[arm]]
        for k in ("mean", "p5", "p50", "p95", "min", "max"):
            if k == "mean": se = sd(eff) / math.sqrt(len(eff))
            else: se = sd([x[k] for x in reps])
            t = T575[arm][k]; d = abs(round(st[k], 4) - t)
            add("D-%s-%s" % (arm, k), "(%s) %s effect" % (arm, k), "%+.4f" % t, "%+.4f" % st[k], "3 SE = %.4f (SE %.4f); x sqrt2: %.4f" % (3 * se, se, 3 * se * math.sqrt(2)),
                d <= 3 * se + 1e-9, rel("judged.json") + ":" + str(line_of(run / "judged.json", '"arm": "%s"' % arm)), "within x sqrt2 reading: %s" % (d <= 3 * se * math.sqrt(2) + 1e-9))
        for k in ("mean", "p5", "p50", "p95"):
            vals = [x[k] for x in reps]; mu = sum(vals) / len(vals); s_ = sd(vals); t = T575[arm][k]
            add("R-%s-%s" % (arm, k), "(%s) %s effect, T575 against my 40 reseeded 20-seed sets (extra, not in plan rule)" % (arm, k), "%+.4f" % t, "%+.4f" % mu,
                "3 SD = %.4f (SD %.4f)" % (3 * s_, s_), abs(t - mu) <= 3 * s_, rel("reps.json") + ":1", "z = %+.2f" % ((t - mu) / s_))
        for k, nm in (("n05", "p < .05"), ("n01", "p < .01")):
            q = (st[k] + .5) / 21; se = math.sqrt(20 * q * (1 - q)); t = T575[arm][k]
            add("D-%s-%s" % (arm, k), "(%s) count %s of 20" % (arm, nm), t, st[k], "3 SE = %.2f (SE %.2f)" % (3 * se, se), abs(st[k] - t) <= 3 * se, rel("judged.json") + ":" + str(line_of(run / "judged.json", '"arm": "%s"' % arm)))
    ca = summ["a"]["n05"] <= 2; cb = summ["b"]["n05"] >= 10
    add("C-a", "control (a) clean: p < .05 on at most 2 of 20", "True (19/20)", "%s (%d/20)" % (ca, 20 - summ["a"]["n05"]), "", ca, rel("judged.json") + ":1")
    add("C-b", "control (b) jump: p < .05 on at least 10 of 20", "True (12/20)", "%s (%d/20)" % (cb, summ["b"]["n05"]), "", cb, rel("judged.json") + ":1")
    inside = summ["b"]["p5"] <= vo["diff"] <= summ["b"]["p95"]
    add("V-verdict", "Voynich +.0132 inside (b) P5-P95 [%+.4f, %+.4f]" % (summ["b"]["p5"], summ["b"]["p95"]), "explained by topic", "explained by topic" if (ca and cb and inside) else "NOT explained by topic", "", ca and cb and inside, rel("judged.json") + ":1")
    for sec, t in SECT.items():
        s = L["sections"][sec]; se = math.sqrt(s["p"] * (1 - s["p"]) / 10000)
        ok = (s["pages"], s["across"], s["within"]) == t[:3] and round(s["m"], 4) == t[3] and round(s["o"], 4) == t[4] and round(s["diff"], 4) == t[5] and abs(round(s["p"], 4) - t[6]) <= 3 * se
        add("X-sec-" + sec, "descriptive section %s (pages/across/within, JSD, effect, p)" % sec, "%d/%d/%d %.4f %.4f %+.4f %.4f" % t, "%d/%d/%d %.4f %.4f %+.4f %.4f" % (s["pages"], s["across"], s["within"], s["m"], s["o"], s["diff"], s["p"]), "p 3 SE = %.4f" % (3 * se), ok, rel("layout.json") + ":" + str(line_of(run / "layout.json", '"%s": {' % sec)))
    eb = [r["diff"] for r in E["b2"]]; sb = stats(eb); sb["n05"] = sum(r["p"] < .05 for r in E["b2"]); sb["n01"] = sum(r["p"] < .01 for r in E["b2"])
    for k in ("mean", "p5", "p50", "p95", "min", "max", "n05", "n01"):
        add("X-b2-" + k, "exploratory (b2) " + k, T575["b2"][k], "%+.4f" % sb[k] if k not in ("n05", "n01") else sb[k], "no bar", True, rel("explore.json") + ":1", "exploratory")
    with open(out / "checks.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(["id", "check", "T575", "mine", "tolerance", "result", "file:line", "note"]); w.writerows(rows)
    with open(out / "unstated.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["convention_changed", "paragraphs", "tokens", "voynich_across", "voynich_within", "voynich_effect", "voynich_p", "a0_pairs", "a0_effect"])
        for k, e in TG.items():
            a = e.get("a0"); lo2, v2 = e["layout"], e["voynich"]
            w.writerow([k, lo2["paragraphs"], lo2["tokens"], v2["across"], v2["within"], "%+.4f" % v2["diff"], "%.4f" % v2["p"],
                        "%d/%d" % (a["across"], a["within"]) if a else "", "%+.4f" % a["diff"] if a else ""])
    fails = [r for r in rows if r[5] == "FAIL"]
    sec2 = [r for r in rows if r[5] == "pass" and str(r[7]).startswith("within x sqrt2 reading: False")]
    print(json.dumps({"fails": [r[0] for r in fails], "n": len(rows)}))
    lines = ["| Arm | Mean | P5 | Median | P95 | Min | Max | p<.05 | p<.01 |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for arm, nm in (("a", "(a) running text"), ("b", "(b) new chapter per paragraph")):
        s = summ[arm]; lines.append("| %s | %+.4f | %+.4f | %+.4f | %+.4f | %+.4f | %+.4f | %d/20 | %d/20 |" % (nm, s["mean"], s["p5"], s["p50"], s["p95"], s["min"], s["max"], s["n05"], s["n01"]))
    s = sb; lines.append("| (b2) exploratory | %+.4f | %+.4f | %+.4f | %+.4f | %+.4f | %+.4f | %d/20 | %d/20 |" % (s["mean"], s["p5"], s["p50"], s["p95"], s["min"], s["max"], s["n05"], s["n01"]))
    (out / "tables.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
