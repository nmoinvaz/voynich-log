"""T1467: compare a recount with the T421d and T421d2 reports.

Usage: python3 -I -B scripts/t1467_compare.py WT OUT REPLAY_DIR OWN_DIR [SECOND_OWN_DIR]
WT is the worktree (reports read from results/t421d and results/t421d2). Writes OUT/checks.csv and OUT/compare.md.
Exact fields come from the replay run and are also required of the own run; draw-based fields are judged on the
own run with the plan's tolerance: 4 * sqrt(SE_t^2 + SE_o^2) + half the last printed digit.
"""
import csv
import json
import math
import os
import re
import sys

R1 = "results/t421d/t421d.md"
R2 = "results/t421d2/t421d2.md"


def rows(path, header_cols):
    out = []
    for i, line in enumerate(open(path, encoding="utf-8"), 1):
        if line.startswith("| ") and re.match(r"\| (ZL|IT) \|", line):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) == header_cols:
                out.append((i, cells))
    return out


def num(s):
    return float(s)


def share_tol(t, o, n_t, n_o):
    ht, ho = round(t * n_t), round(o * n_o)
    if t in (0.0, 1.0) or o in (0.0, 1.0) or ht in (0, n_t) or ho in (0, n_o):
        pbar = (ht + ho + 1) / (n_t + n_o + 2)
        se_t = math.sqrt(pbar * (1 - pbar) / n_t)
        se_o = math.sqrt(pbar * (1 - pbar) / n_o)
    else:
        se_t = math.sqrt(t * (1 - t) / n_t)
        se_o = math.sqrt(o * (1 - o) / n_o)
    return 4 * math.sqrt(se_t ** 2 + se_o ** 2) + 0.005


def draw_tol(se_o, n_o, n_t):
    se_t = se_o * math.sqrt(n_o / n_t)
    return 4 * math.sqrt(se_t ** 2 + se_o ** 2) + 0.005


def fmt_best(top):
    return ", ".join("`%s` %.2f" % (x, v) for x, v in top)


def fmt_ctx(lst):
    return ", ".join("`%s` %.2f" % (x, v) for x, v in lst)


def main():
    wt, out, rep_dir, own_dir = sys.argv[1:5]
    second = sys.argv[5] if len(sys.argv) > 5 else None
    rep = json.load(open(os.path.join(rep_dir, "recount.json")))
    own = json.load(open(os.path.join(own_dir, "recount.json")))
    nd_o, nb_o = own["d"][next(iter(own["d"]))]["draws"], own["d"][next(iter(own["d"]))]["boots"]
    checks = []

    def add(table, lay, g, field, kind, deciding, target, rv, ov, tol, ok, loc):
        checks.append(dict(table=table, layout=lay, glyph=g, field=field, kind=kind, deciding="Y" if deciding else "N",
                           target=target, replay=rv, own=ov, tolerance=tol, ok="Y" if ok else "N", report_line=loc))

    t1 = rows(os.path.join(wt, R1), 7)
    v1 = rows(os.path.join(wt, R1), 10)
    t2 = rows(os.path.join(wt, R2), 9)
    for ln, c in t1:
        lay, g = c[0], c[1].strip("`")
        key = "%s:%s" % (lay, g)
        r, o = rep["d"][key], own["d"][key]
        loc = "%s:%d" % (R1, ln)
        add("T421d controls", lay, g, "n", "exact", True, c[2], str(r["n"]), str(o["n"]), "", c[2] == str(r["n"]) == str(o["n"]), loc)
        t = num(c[3])
        add("T421d controls", lay, g, "slip source named", "draw", True, t, "%.2f" % r["named"], "%.4f" % o["named"],
            "%.4f" % share_tol(t, o["named"], 200, nd_o), abs(t - o["named"]) <= share_tol(t, o["named"], 200, nd_o), loc)
        m = re.match(r"(-?[\d.]+) \((-?[\d.]+)\)", c[4])
        tm, tp = num(m[1]), num(m[2])
        tol = draw_tol(o["slip_mean_se"], nd_o, 200)
        add("T421d controls", lay, g, "slip LL mean", "draw", True, tm, "%.2f" % r["slip_mean"], "%.4f" % o["slip_mean"], "%.4f" % tol, abs(tm - o["slip_mean"]) <= tol, loc)
        tol = draw_tol(o["slip_p5_se"], nd_o, 200)
        add("T421d controls", lay, g, "slip 5th pct", "draw", True, tp, "%.2f" % r["slip_p5"], "%.4f" % o["slip_p5"], "%.4f" % tol, abs(tp - o["slip_p5"]) <= tol, loc)
        m = re.match(r"(-?[\d.]+) \((-?[\d.]+)\)", c[5])
        tm, tp = num(m[1]), num(m[2])
        tol = draw_tol(o["letter_mean_se"], nd_o, 200)
        add("T421d controls", lay, g, "letter best-other mean", "draw", True, tm, "%.2f" % r["letter_mean"], "%.4f" % o["letter_mean"], "%.4f" % tol, abs(tm - o["letter_mean"]) <= tol, loc)
        tol = draw_tol(o["letter_p95_se"], nd_o, 200)
        add("T421d controls", lay, g, "letter 95th pct", "draw", True, tp, "%.2f" % r["letter_p95"], "%.4f" % o["letter_p95"], "%.4f" % tol, abs(tp - o["letter_p95"]) <= tol, loc)
        want = c[6]
        add("T421d controls", lay, g, "pass flag", "call", True, want, "pass" if r["ok"] else "FAIL", "pass" if o["ok"] else "FAIL", "", want == ("pass" if r["ok"] else "FAIL") == ("pass" if o["ok"] else "FAIL"), loc)
    for ln, c in v1:
        lay, g = c[0], c[1].strip("`")
        key = "%s:%s" % (lay, g)
        r, o = rep["d"][key], own["d"][key]
        loc = "%s:%d" % (R1, ln)
        s = "%d (A %d, B %d)" % (r["n"], r["A"], r["B"])
        add("T421d voynich", lay, g, "tokens (A, B)", "exact", True, c[2], s, "%d (A %d, B %d)" % (o["n"], o["A"], o["B"]), "", c[2] == s == "%d (A %d, B %d)" % (o["n"], o["A"], o["B"]), loc)
        add("T421d voynich", lay, g, "best units (LL)", "exact", True, c[3], fmt_best(r["top"]), fmt_best(o["top"]), "", c[3] == fmt_best(r["top"]) == fmt_best(o["top"]), loc)
        t = num(c[4])
        tol = share_tol(t, o["support"], 1000, nb_o)
        add("T421d voynich", lay, g, "support", "draw", True, t, "%.2f" % r["support"], "%.4f" % o["support"], "%.4f" % tol, abs(t - o["support"]) <= tol, loc)
        t = num(c[5])
        tol = draw_tol(o["bar_se"], nd_o, 200)
        add("T421d voynich", lay, g, "slip-of-c* bar", "draw", True, t, "%.2f" % r["bar"], "%.4f" % o["bar"], "%.4f" % tol, abs(t - o["bar"]) <= tol, loc)
        t = num(c[6])
        tol = draw_tol(o["letter_p95_se"], nd_o, 200)
        add("T421d voynich", lay, g, "letter 95th pct", "draw", True, t, "%.2f" % r["letter_p95"], "%.4f" % o["letter_p95"], "%.4f" % tol, abs(t - o["letter_p95"]) <= tol, loc)
        add("T421d voynich", lay, g, "before top 3", "exact", True, c[7], fmt_ctx(r["before"]), fmt_ctx(o["before"]), "", c[7] == fmt_ctx(r["before"]) == fmt_ctx(o["before"]), loc)
        add("T421d voynich", lay, g, "after top 3", "exact", True, c[8], fmt_ctx(r["after"]), fmt_ctx(o["after"]), "", c[8] == fmt_ctx(r["after"]) == fmt_ctx(o["after"]), loc)
        rd = lambda d: d["reading"] if d["ok"] else "not scored"
        add("T421d voynich", lay, g, "reading", "call", True, c[9], rd(r), rd(o), "", c[9] == rd(r) == rd(o), loc)
    for ln, c in t2:
        lay, g = c[0], c[1].strip("`")
        key = "%s:%s" % (lay, g)
        r, o = rep["d2"][key], own["d2"][key]
        loc = "%s:%d" % (R2, ln)
        add("T421d2", lay, g, "n", "exact", True, c[2], str(r["n"]), str(o["n"]), "", c[2] == str(r["n"]) == str(o["n"]), loc)
        m = re.match(r"`(\w+)` \(([\d.]+)\)", c[3])
        add("T421d2", lay, g, "c*", "exact", True, m[1], r["cstar"], o["cstar"], "", m[1] == r["cstar"] == o["cstar"], loc)
        t = num(m[2])
        tol = share_tol(t, o["support"], 1000, nb_o)
        add("T421d2", lay, g, "c* support", "draw", True, t, "%.2f" % r["support"], "%.4f" % o["support"], "%.4f" % tol, abs(t - o["support"]) <= tol, loc)
        m = re.match(r"([\d.]+) \((-?[\d.]+), (-?[\d.]+)\)", c[4])
        t = num(m[1])
        tol = share_tol(t, o["named"], 200, nd_o)
        add("T421d2", lay, g, "slips named", "draw", True, t, "%.2f" % r["named"], "%.4f" % o["named"], "%.4f" % tol, abs(t - o["named"]) <= tol, loc)
        t = num(m[2])
        tol = draw_tol(o["slip_mean_se"], nd_o, 200)
        add("T421d2", lay, g, "slip LL mean", "draw", True, t, "%.2f" % r["slip_mean"], "%.4f" % o["slip_mean"], "%.4f" % tol, abs(t - o["slip_mean"]) <= tol, loc)
        t = num(m[3])
        tol = draw_tol(o["slip_p5_se"], nd_o, 200)
        add("T421d2", lay, g, "slip 5th pct (bar)", "draw", True, t, "%.2f" % r["slip_p5"], "%.4f" % o["slip_p5"], "%.4f" % tol, abs(t - o["slip_p5"]) <= tol, loc)
        m = re.match(r"([\d.]+) \(`(\w+)` (-?[\d.]+)\)", c[5])
        t = num(m[1])
        tol = share_tol(t, o["under"], 200, nd_o)
        add("T421d2", lay, g, "other units under bar", "draw", True, t, "%.2f" % r["under"], "%.4f" % o["under"], "%.4f" % tol, abs(t - o["under"]) <= tol, loc)
        add("T421d2", lay, g, "closest unit", "exact", False, m[2], r["closest"], o["closest"], "", m[2] == r["closest"] == o["closest"], loc)
        t = num(m[3])
        tol = draw_tol(max(o["closest_se"], 1e-9), nd_o, 200)
        add("T421d2", lay, g, "closest unit LL", "draw", False, t, "%.2f" % r["closest_ll"], "%.4f" % o["closest_ll"], "%.4f" % tol, abs(t - o["closest_ll"]) <= tol, loc)
        add("T421d2", lay, g, "pass flag", "call", True, c[6], "pass" if r["ok"] else "FAIL", "pass" if o["ok"] else "FAIL", "", c[6] == ("pass" if r["ok"] else "FAIL") == ("pass" if o["ok"] else "FAIL"), loc)
        t = num(c[7])
        add("T421d2", lay, g, "LL_c*(glyph)", "exact", True, t, "%.2f" % r["ll_cstar"], "%.2f" % o["ll_cstar"], "", "%.2f" % t == "%.2f" % r["ll_cstar"] == "%.2f" % o["ll_cstar"], loc)
        rd = lambda d: d["reading"] if d["ok"] else "not scored"
        add("T421d2", lay, g, "reading", "call", True, c[8], rd(r), rd(o), "", c[8] == rd(r) == rd(o), loc)
    for path, key, tag in ((R1, "verdict_d", "T421d"), (R2, "verdict_d2", "T421d2")):
        for i, line in enumerate(open(os.path.join(wt, path), encoding="utf-8"), 1):
            if line.startswith("Verdict:"):
                add(tag + " verdict", "", "", "verdict line", "call", True, line.strip(), rep[key], own[key], "", line.strip() == rep[key] == own[key], "%s:%d" % (path, i))
    exploratory = re.compile(r"`(\w)` under `(\w)` (-?[\d.]+) vs (-?[\d.]+)")
    prose = open(os.path.join(wt, R1), encoding="utf-8").read()
    for i, line in enumerate(open(os.path.join(wt, R1), encoding="utf-8"), 1):
        for g, c, ll, bar in exploratory.findall(line):
            key = "ZL:" + g
            o = own["d"][key]
            tol = draw_tol(o["bar_se"], nd_o, 200)
            add("T421d prose", "ZL", g, "LL_c* vs bar (%s)" % c, "draw", False, "%s vs %s" % (ll, bar),
                "%.2f vs %.2f" % (rep["d"][key]["ll_cstar"], rep["d"][key]["bar"]),
                "%.2f vs %.4f" % (o["ll_cstar"], o["bar"]), "%.4f" % tol,
                "%.2f" % num(ll) == "%.2f" % o["ll_cstar"] and abs(num(bar) - o["bar"]) <= tol, "%s:%d" % (R1, i))
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "checks.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(checks[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(checks)
    dec = [c for c in checks if c["deciding"] == "Y"]
    bad = [c for c in checks if c["ok"] == "N"]
    lines = ["checks: %d (deciding %d); failing %d (deciding %d)" % (len(checks), len(dec), len(bad), sum(1 for c in bad if c["deciding"] == "Y"))]
    for c in bad:
        lines.append("FAIL %s | %s %s | %s | target %s | replay %s | own %s | tol %s | %s" % (
            c["table"], c["layout"], c["glyph"], c["field"], c["target"], c["replay"], c["own"], c["tolerance"], c["report_line"]))
    if second:
        a = open(os.path.join(own_dir, "recount.json"), "rb").read()
        b = open(os.path.join(second, "recount.json"), "rb").read()
        lines.append("second own run byte-identical: %s" % (a == b))
    open(os.path.join(out, "compare.md"), "w", newline="\n").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
