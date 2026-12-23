"""T1448: compare recount.json files with the logged T110 and T116 values under plan.md's tolerances.

Usage: python -I -B t1448_compare.py DISCARD_JSON KEEP_JSON OUT_DIR
Writes checks.csv and tables.md in OUT_DIR. Standard library only.
"""
import sys, os, json, math, random, csv

T110 = {"Latin A": (4486, .2, .2, 61, 4345, 19), "Italian A": (4504, .3, .2, 109, 4363, 20),
        "Latin B": (3422, .2, .2, 47, 3281, 21), "Italian B": (3428, .2, .2, 72, 3288, 22)}
T116 = {"Latin A": (90, 61, 106, 34), "Italian A": (88, 69, 99, 35), "Latin B": (85, 45, 146, 36), "Italian B": (87, 72, 105, 37)}
VOY = {"A": (1557, 7.2, 2.5, 2.1, -9, 1443, 3), "B": (2467, 9.3, 3.9, 2.6, 6, 2385, 4)}

def mean(x): return sum(x) / len(x)
def sd(x):
    m = mean(x)
    return math.sqrt(sum((v - m) ** 2 for v in x) / (len(x) - 1))
def pct(x, p):
    s = sorted(x)
    pos = p * (len(s) - 1)
    lo = int(math.floor(pos))
    hi = min(lo + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (pos - lo)
def boot_se(x, p, rng):
    v = [pct([rng.choice(x) for _ in x], p) for _ in range(2000)]
    return sd(v)

def evaluate(data, tag, rows, tables):
    rng = random.Random(1448)
    for key, (lines, last, first, kept, pairs, ln) in T110.items():
        r = data["t110"][key]
        seeds = data["t116"][key]
        src = f"results/t109_112.md:{ln}"
        for what, tgt, vals, seed1, h, scale in (("last info", last, [100 * s["last"] for s in seeds], 100 * r["last"], .05, 1),
                                                  ("first info", first, [100 * s["first"] for s in seeds], 100 * r["first"], .05, 1),
                                                  ("kept", kept, [100 * s["kept"] for s in seeds], 100 * r["kept"], .5, 1)):
            own = mean(vals)
            se_o = sd(vals) / math.sqrt(20)
            se_t = se_o * math.sqrt(20 / 1)
            tol = 4 * math.sqrt(se_t ** 2 + se_o ** 2) + h
            deciding = what != "first info"
            rows.append([tag, f"T110 {key} {what}", "deciding" if deciding else "reported", src, tgt, round(own, 3), round(se_t, 3), round(se_o, 3),
                         round(tol, 3), round(abs(own - tgt), 3), "pass" if abs(own - tgt) <= tol else "FAIL", "mean of 20 wraps"])
            rows.append([tag, f"T110 {key} {what} seed 1", "exact", src, tgt, round(seed1, 1 if what != "kept" else 0), "", "", "", "",
                         "pass" if (f"{seed1:.1f}" if what != "kept" else f"{seed1:.0f}") == (f"{tgt:.1f}" if what != "kept" else f"{tgt:.0f}") else "FAIL", "single wrap, seed 1, printed digits"])
        for what, tgt, own in (("lines", lines, r["lines"]), ("pairs", pairs, r["pairs"])):
            rows.append([tag, f"T110 {key} {what} seed 1", "exact", src, tgt, own, "", "", "", "", "pass" if tgt == own else "FAIL", "count"])
    for key, (m, p10, p90, ln) in T116.items():
        seeds = data["t116"][key]
        ks = [100 * s["kept"] for s in seeds]
        src = f"results/t113_116.md:{ln}"
        se = sd(ks) / math.sqrt(20)
        for what, tgt, own, se_o, h in (("mean", m, mean(ks), se, .5),
                                         ("p10", p10, pct(ks, .1), boot_se(ks, .1, rng), .5),
                                         ("p90", p90, pct(ks, .9), boot_se(ks, .9, rng), .5)):
            tol = 4 * math.sqrt(se_o ** 2 + se_o ** 2) + h
            rows.append([tag, f"T116 {key} {what}", "deciding", src, tgt, round(own, 3), round(se_o, 3), round(se_o, 3), round(tol, 3),
                         round(abs(own - tgt), 3), "pass" if abs(own - tgt) <= tol else "FAIL", "linear-interpolated percentile" if what != "mean" else "mean of 20 seeds"])
        s = sorted(ks)
        for what, tgt, own in (("p10", p10, s[2]), ("p90", p90, s[17]), ("mean", m, mean(ks))):
            rows.append([tag, f"T116 {key} {what} order statistic", "exact", src, tgt, round(own), "", "", "", "",
                         "pass" if f"{own:.0f}" == f"{tgt:.0f}" else "FAIL", "3rd lowest / 3rd highest / mean, printed whole percent"])
    for L, (lines, wpl, f, l, kept, pairs, ln) in VOY.items():
        r = data["voynich"][L]
        src = f"results/t106.md:{ln}"
        for what, tgt, own in (("lines", lines, r["lines"]), ("pairs", pairs, r["pairs"]), ("words per line", wpl, round(r["wpl"], 1)),
                               ("first info", f, round(100 * r["first"], 1)), ("last info", l, round(100 * r["last"], 1)),
                               ("kept", kept, round(100 * r["kept"]))):
            rows.append([tag, f"Voynich {L} {what}", "reference", src, tgt, own, "", "", "", "", "pass" if tgt == own else "FAIL", "exact"])

def calls(data):
    out = []
    ms = {k: mean([s["kept"] for s in v]) * 100 for k, v in data["t116"].items()}
    out.append(("T116 follows (all four means >= 80%)", all(v >= 80 for v in ms.values()), ", ".join(f"{k} {v:.1f}%" for k, v in ms.items())))
    last_ok = all(100 * r["last"] < .5 for r in data["t110"].values())
    straddle = {k: (min(s["kept"] for s in v) * 100, max(s["kept"] for s in v) * 100) for k, v in data["t116"].items()}
    anyst = [k for k, (lo, hi) in straddle.items() if lo <= 50 and hi >= 80]
    out.append(("T110 follows (all last info < 0.5%, and some text's 20 wraps reach <= 50% and >= 80%)", last_ok and bool(anyst),
                "last info max %.2f%%; straddling texts: %s" % (100 * max(r["last"] for r in data["t110"].values()), ", ".join(anyst) or "none")))
    lit = []
    for k, r in data["t110"].items():
        lit.append(f"{k}: kept {100 * r['kept']:.0f}%, last {100 * r['last']:.1f}% -> " + ("explains (kept <= 50%)" if 100 * r["kept"] <= 50 else "ruled out (kept >= 80%)" if 100 * r["kept"] >= 80 else "neither"))
    return out, lit, straddle

def main():
    dj, kj, out = sys.argv[1:4]
    D, K = json.load(open(dj)), json.load(open(kj))
    rows = []
    evaluate(D, "logged-era (braces deleted)", rows, None)
    evaluate(K, "current (braces kept)", rows, None)
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "checks.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["reading", "row", "role", "source file:line", "target", "own", "SE_target", "SE_own", "tolerance", "abs diff", "result", "note"])
        w.writerows(rows)
    with open(os.path.join(out, "tables.md"), "w", newline="", encoding="utf-8") as f:
        for tag, data in (("logged-era reading (braces deleted)", D), ("current reading (braces kept)", K)):
            f.write(f"### {tag}\n\n| Text | Lines | Pairs | Last info | First info | Kept, seed 1 | 20 wraps: mean | P10 | P90 | min | max |\n|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|\n")
            for key, r in data["t110"].items():
                ks = sorted(100 * s["kept"] for s in data["t116"][key])
                f.write(f"| {key} | {r['lines']:,} | {r['pairs']:,} | {100*r['last']:.1f}% | {100*r['first']:.1f}% | {100*r['kept']:.0f}% | {mean(ks):.0f}% | {ks[2]:.0f}% | {ks[17]:.0f}% | {ks[0]:.0f}% | {ks[-1]:.0f}% |\n")
            f.write("\n| Voynich | Lines | Words/line | First | Last | Kept (pairs) |\n|---|---:|---:|---:|---:|---:|\n")
            for L, r in data["voynich"].items():
                f.write(f"| {L} | {r['lines']:,} | {r['wpl']:.1f} | {100*r['first']:.1f}% | {100*r['last']:.1f}% | {100*r['kept']:.0f}% ({r['pairs']:,}) |\n")
            c, lit, st = calls(data)
            f.write("\n")
            for name, ok, why in c:
                f.write(f"- {name}: **{'yes' if ok else 'no'}** ({why})\n")
            f.write("- Literal T109/T110 rule per text: " + "; ".join(lit) + "\n\n")
    bad = [r for r in rows if r[10] == "FAIL"]
    for tag in ("logged-era (braces deleted)", "current (braces kept)"):
        sub = [r for r in rows if r[0] == tag]
        print(tag, len(sub), "checks,", sum(r[10] == "FAIL" for r in sub), "fail")
    for r in bad:
        print("FAIL", r[0], r[1], r[2], r[3], "target", r[4], "own", r[5])

if __name__ == "__main__":
    main()
