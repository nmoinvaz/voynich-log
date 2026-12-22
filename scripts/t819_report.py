"""T819. Collect results/t819/runs/*.json into results/t819/t819.csv and tables.md.

Usage: t819_report.py OUTDIR      (OUTDIR = results/t819)
Primary rows: the runs without options (Random(819)). Exploratory rows: those plus --seed=8191..8199 (200 draws).
"""
import csv
import json
import re
import sys
from math import exp, lgamma, log
from pathlib import Path

OUT = Path(sys.argv[1]).resolve()
RUNS = OUT / "runs"
LOGGED = {  # producer's logged fixed-plant gate numbers (results/tNNN)
    ("F732", "ZL3b", "opening"): 20, ("F732", "ZL3b", "any"): 20,
    ("F757", "ZL3b", ""): 20, ("F757", "IT2a", ""): 20, ("F757", "GC2a", ""): 20,
    ("F763", "ZL3b", ""): 20, ("F763", "IT2a", ""): 20, ("F763", "GC2a", ""): 20,
    ("F857", "ZL3b", "A"): 20, ("F857", "ZL3b", "B"): 19, ("F857", "IT2a", "A"): 19, ("F857", "IT2a", "B"): 19,
}
FINDING = dict(t653="F732", t661="F757", t679="F763", t765="F857")
SEEDS = ["", *[f"_seed{s}" for s in range(8191, 8200)]]


def load(task, mode, suffix=""):
    p = RUNS / f"{task}_{mode}{suffix}.json"
    return json.loads(p.read_text()) if p.exists() else None


def units(task, d):
    """{(reading, part): (detected, false-or-None)} from one run."""
    if d is None:
        return {}
    if task == "t653":
        return {("ZL3b", "opening"): (int(d["rows"]["Opening"][4]), None), ("ZL3b", "any"): (int(d["rows"]["Any"][4]), None)}
    if task == "t661":
        out = {}
        for name, r in d["readings"].items():
            row = next(x for x in r["rows"] if len(x) == 11 and x[-1] in ("pass", "untestable"))
            out[(name, "")] = (int(row[7]), int(row[8]))
        return out
    if task == "t679":
        return {(n, ""): (r["planted"], r["clean"]) for n, r in d["readings"].items()}
    return {(rd, s): (v["detected"], v["false"]) for rd, x in d["readings"].items() for s, v in x.items()}


def bar(task, key, hits, false):
    if task == "t653":
        return hits == 20 if key[1] == "opening" else hits >= 18
    if task == "t661" or task == "t679":
        return hits >= 18 and false <= 1
    return hits >= 16 if key[0] == "ZL3b" else None


def binom_tail(n, p, k):
    return sum(exp(lgamma(n + 1) - lgamma(i + 1) - lgamma(n - i + 1) + i * log(p) + (n - i) * log(1 - p)) for i in range(k, n + 1))


def pooled(task, mode):
    tot = {}
    for s in SEEDS:
        for key, (h, f) in units(task, load(task, mode, s)).items():
            a = tot.setdefault(key, [0, 0, 0, 0])
            a[0] += h
            a[1] += 20
            a[2] += f or 0
            a[3] += 1
    return tot


def main():
    rows = []
    verdicts = {}
    for task in FINDING:
        fixed, fixed819, binom, weak = (units(task, load(task, m)) for m in ("fixed", "fixed819", "binomial", "weak"))
        expl = pooled(task, "binomial")
        fix200 = pooled(task, "fixed819")
        for key in binom:
            h, f = binom[key]
            met = bar(task, key, h, f)
            reading, part = key
            rows.append(dict(
                finding=FINDING[task], task=task, reading=reading, part=part,
                logged_fixed=LOGGED.get((FINDING[task],) + key, ""),
                fixed_rerun=fixed[key][0], fixed819=fixed819[key][0], binomial=h, draws=20,
                binomial_false=f if f is not None else "", weak30=weak[key][0],
                bar=({"t653": "opening 20/20; any >=18/20", "t661": ">=18/20, false <=1", "t679": ">=18/20, clean <=1",
                      "t765": "ZL3b >=16/20 in A and B"}[task]),
                bar_met={True: "yes", False: "no", None: "beside"}[met],
                explore_hits=expl[key][0], explore_draws=expl[key][1], explore_runs=expl[key][3],
                explore_rate=f"{expl[key][0] / expl[key][1]:.3f}",
                fixed819_hits=fix200[key][0] if key in fix200 else "", fixed819_draws=fix200[key][1] if key in fix200 else ""))
            if met is not None and not (task == "t653" and part == "any" and False):
                verdicts.setdefault(task, []).append(met)
    cap = {}
    for s in SEEDS:
        for key, (h, f) in units("t661", load("t661", "binomial", "_cap1" + s)).items():
            a = cap.setdefault(key, [0, 0])
            a[0] += h
            a[1] += 20
    for r in rows:
        if r["task"] == "t661":
            a = cap.get((r["reading"], r["part"]))
            r["capped_hits"], r["capped_draws"] = (a if a else ("", ""))
        else:
            r["capped_hits"] = r["capped_draws"] = ""
    # exact per-draw rate for T653
    t = load("t653", "fixed")
    n, asked = t["universe"]["opening"], t["asked"]["opening"]
    need = -(-4 * n // 100)
    exact = binom_tail(n, asked / n, need)
    for r in rows:
        r["exact_rate"] = f"{exact:.4f}" if (r["task"] == "t653" and r["part"] == "opening") else ""
    for r in rows:
        r["call"] = ""
    for task, mets in verdicts.items():
        call = "backed" if all(mets) else "flag"
        for r in rows:
            if r["task"] == task:
                r["call"] = call
    t661 = load("t661", "binomial")
    for r in rows:
        r["ceiling"] = r["target"] = ""
        if r["task"] == "t661":
            row = next(x for x in t661["readings"][r["reading"]]["rows"] if len(x) == 11 and x[-1] in ("pass", "untestable"))
            r["ceiling"], r["target"] = row[2], row[4]
    fields = list(rows[0])
    with open(OUT / "t819.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    print(f"T653 opening: n {n}, plant {asked}, need {need}, exact per-draw detection {exact:.4f}")
    for r in rows:
        print(" | ".join(str(r[k]) for k in ("finding", "reading", "part", "logged_fixed", "fixed_rerun", "fixed819", "binomial",
                                              "binomial_false", "weak30", "bar_met", "explore_hits", "explore_draws", "fixed819_hits", "fixed819_draws", "ceiling", "target", "capped_hits", "capped_draws", "call")))


main()
