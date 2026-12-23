#!/usr/bin/env python3
"""T1353: checks.csv, unstated.csv and summary.txt from the compare script's reading and toggles.

usage: t1353_report.py DL_IVTFF OUT [--big N]
"""
import csv
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1353_compare as C
import t1353_recount as R

TARGET = {
    "A": {"pairs": 1064, "real": "5.7", "shuf": 0.138, "ratio": 0.42},
    "B": {"pairs": 1380, "real": "9.9", "shuf": 0.155, "ratio": 0.64},
}
SQ = math.sqrt(2)
SWEEP = [("minpara", 0), ("minpara", 3), ("null", "page"), ("words", "any"), ("pages", "all"),
         ("start", "pct"), ("start", "marker3"), ("nested", "loop"), ("tilde", "gap"),
         ("braces", "keep"), ("braces", "dropword"), ("glyph", "char")]


def judge(lang, r):
    t = TARGET[lang]
    shuf = r["shuf"]
    ratio = r["real"] / shuf
    tol_s = 4 * SQ * r["se"] + 0.0005
    tol_r = 4 * SQ * float(ratio) * r["se"] / float(shuf) + 0.005
    res = {
        "pairs": (r["pairs"] == t["pairs"], t["pairs"], r["pairs"], "exact"),
        "real": ("%.1f" % (100 * r["real"]) == t["real"], t["real"] + "%",
                 "%.1f%% (%d/%d)" % (100 * r["real"], r["hits"], r["pairs"]), "exact at 1 decimal"),
        "shuffled": (abs(float(shuf) - t["shuf"]) <= tol_s, "%.1f%%" % (100 * t["shuf"]),
                     "%.2f%%" % (100 * shuf), "+-%.2f points" % (100 * tol_s)),
        "ratio": (abs(float(ratio) - t["ratio"]) <= tol_r, "%.2f" % t["ratio"], "%.3f" % ratio,
                  "+-%.3f" % tol_r),
        "p": (r["le"] == 0, "floor .005", "%.4f (%d of %d draws <= real)" % (r["p"], r["le"], r["draws"]),
              "floor matches floor"),
    }
    return res


def load(dl, cfg):
    Z = C.zl_lines(os.path.join(dl, "ZL3b-n.txt"), cfg)
    return {L: C.runs_for(Z, L, cfg) for L in "AB"}


def pair_map(runs):
    out = {}
    for rr in runs:
        for a, b in zip(rr, rr[1:]):
            out[(a[2], b[2])] = a[1] == b[1]
    return out


def lines_of(keys):
    return ";".join("ZL3b-n.txt:%d-%d" % k for k in sorted(keys))


def main(argv):
    R.set_priority()
    big = 0
    pos = []
    i = 0
    while i < len(argv):
        if argv[i] == "--big":
            big = int(argv[i + 1]); i += 2
        else:
            pos.append(argv[i]); i += 1
    dl, out = pos
    os.makedirs(out, exist_ok=True)
    base = dict(C.DEFAULTS)
    keepc = dict(base, braces="keep")
    readings = [("logged-era (braces discarded)", base), ("committed code (braces kept)", keepc)]
    runs = {name: load(dl, cfg) for name, cfg in readings}
    pm = {name: {L: pair_map(runs[name][L]) for L in "AB"} for name, _ in readings}
    ref_name = readings[0][0]
    rows = []
    summ = []
    results = {}
    for name, cfg in readings:
        for L in "AB":
            r = C.summarize(runs[name][L], cfg, "1353:judged:" + L)
            results[(name, L)] = r
            res = judge(L, r)
            if name == ref_name:
                cases = {k: "" for k in res}
            else:
                ref, own = pm[ref_name][L], pm[name][L]
                only_ref = set(ref) - set(own)
                only_own = set(own) - set(ref)
                flips = {k for k in set(ref) & set(own) if ref[k] != own[k]}
                cases = {"pairs": ("only in logged-era: " + lines_of(only_ref) + " | only in committed: " +
                                   lines_of(only_own)).strip(),
                         "real": "equal-glyph status differs at: " + lines_of(flips) if flips or only_ref or only_own else "",
                         "shuffled": "", "ratio": "", "p": ""}
                cases["real"] = ("equal-glyph status differs at: " + lines_of(flips) +
                                 "; pair set differs (see pairs)") if (flips or only_ref or only_own) else ""
            for k, (ok, tgt, own_v, tol) in res.items():
                rows.append([name, L, k, tgt, own_v, tol, "match" if ok else "FAIL", "" if ok else cases[k]])
            summ.append((name, L, all(v[0] for v in res.values())))
    with open(os.path.join(out, "checks.csv"), "w", newline="\n") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["reading", "language", "check", "target", "own", "tolerance", "result", "failing_cases"])
        w.writerows(rows)
    # call
    call = {}
    for name, _ in readings:
        call[name] = any(float(results[(name, L)]["real"] / results[(name, L)]["shuf"]) <= 0.8 and
                         results[(name, L)]["p"] < Fraction01() for L in "AB")
    # sweep around the logged-era reading
    srows = []
    for key, alt in SWEEP:
        cfg = dict(base)
        cfg[key] = alt
        rr = load(dl, cfg)
        cells = []
        allm = True
        for L in "AB":
            r = C.summarize(rr[L], cfg, "1353:judged:" + L)
            res = judge(L, r)
            okc = all(v[0] for v in res.values())
            allm = allm and okc
            cells += [r["pairs"], r["hits"], "%.2f" % (100 * r["shuf"]), "%.3f" % (r["real"] / r["shuf"]),
                      ",".join(k for k, v in res.items() if not v[0]) or "-"]
        srows.append([key, base[key], alt] + cells + ["yes" if allm else "no"])
    with open(os.path.join(out, "unstated.csv"), "w", newline="\n") as fh:
        w = csv.writer(fh, lineterminator="\n")
        b = []
        for L in "AB":
            r = results[(ref_name, L)]
            b += [r["pairs"], r["hits"], "%.2f" % (100 * r["shuf"]), "%.3f" % (r["real"] / r["shuf"]), "-"]
        w.writerow(["step", "judged_value", "alternative", "A_pairs", "A_hits", "A_shuf_pct", "A_ratio",
                    "A_failing", "B_pairs", "B_hits", "B_shuf_pct", "B_ratio", "B_failing", "all_match"])
        w.writerow(["(judged reading)", "-", "-"] + b + ["yes"])
        w.writerows(srows)
    # beside: seeds, exact null, big draws, replay with the reviewed seed
    lines = []
    for name, cfg in readings:
        for L in "AB":
            r = results[(name, L)]
            sp = [C.summarize(runs[name][L], cfg, "1353:seed%d:%s" % (k, L))["shuf"] for k in range(20)]
            rep = C.summarize(runs[name][L], cfg, 9, replay=True)
            lines.append("%s | %s | pairs %d hits %d real %.4f%% | judged shuffled %.2f%% (SE %.3f) | "
                         "exact null %.3f%% (%s) | 20 seeds %.2f-%.2f%% | reviewed seed 9 stream %.2f%% ratio %.3f p %.4f" % (
                             name, L, r["pairs"], r["hits"], 100 * r["real"], 100 * r["shuf"], 100 * r["se"],
                             100 * r["exact"], r["exact"] * 1, 100 * min(sp), 100 * max(sp), 100 * rep["shuf"],
                             rep["real"] / rep["shuf"], rep["p"]))
            if big:
                counts = C.draw_counts(runs[name][L], cfg, random.Random("1353:big:" + L), big)
                mean, sd = R.stats(counts)
                z = (r["hits"] - float(mean)) / sd
                le = sum(1 for c in counts if c <= r["hits"])
                lines.append("  %d draws: null mean %.2f sd %.2f, real %d, z %.2f, draws <= real %d" % (
                    big, float(mean), sd, r["hits"], z, le))
    lines.append("call (ratio <= 0.8 and p < .01 in A or B): " +
                 "; ".join("%s: %s" % (n, "habit" if v else "not habit") for n, v in call.items()))
    lines.append("all deciding values match: " + "; ".join("%s %s: %s" % (n, L, ok) for n, L, ok in summ))
    with open(os.path.join(out, "summary.txt"), "w", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))


def Fraction01():
    from fractions import Fraction
    return Fraction(1, 100)


if __name__ == "__main__":
    main(sys.argv[1:])
