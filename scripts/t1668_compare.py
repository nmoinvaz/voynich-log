"""Compare the recount with T1661. Usage: t1668_compare.py RUNDIR CHECKS_CSV [--mutate]

Targets are read with git show from origin/runs/i1264-t1661. Exit 0 when every deciding row passes.
"""
import csv
import io
import json
import math
import os
import re
import statistics
import subprocess
import sys

REF = "origin/runs/i1264-t1661"
BASE = "results/t1661/"
CSVS = ("alignment", "alternatives", "control", "counts", "fifths", "forecast", "forms", "gate", "null",
        "per_twin", "score", "twins")
FAMILIES = ("ch/sh", "o/qo", "t/k")
rows = []


def show(name):
    out = subprocess.run(["git", "show", "%s:%s%s" % (REF, BASE, name)], check=True, capture_output=True)
    return out.stdout.decode("utf-8").replace("\r\n", "\n")


def add(where, item, target, own, ok, tolerance="exact", deciding=True):
    rows.append([BASE + where, item, target, own, tolerance, "yes" if deciding else "no", "pass" if ok else "FAIL"])


def number(text):
    return float(text.replace("\u2212", "-").replace("*", "").strip().rstrip("%"))


def decimals(text):
    text = text.replace("*", "").strip().rstrip("%")
    return len(text.split(".")[1]) if "." in text else 0


def exact(where, item, printed, own, deciding=True):
    d = decimals(printed)
    shown = "%.*f" % (d, own)
    add(where, item, printed.replace("*", "").strip(), shown, float(shown) == number(printed), "exact", deciding)


def near(where, item, printed, own, tol, deciding=True):
    d = decimals(printed)
    tol += 0.5 * 10 ** -d
    add(where, item, printed, "%.*f" % (d, own), abs(own - number(printed)) <= tol, "%.3g" % tol, deciding)


def binomial(where, item, printed_hits, printed_n, hits, n, deciding=True):
    pbar = (printed_hits + hits + 1) / (printed_n + n + 2)
    tol = 4 * math.sqrt(pbar * (1 - pbar) * (1 / printed_n + 1 / n)) * printed_n + 0.5
    add(where, item, "%d/%d" % (printed_hits, printed_n), "%d/%d" % (hits, n),
        abs(hits * printed_n / n - printed_hits) <= tol, "%.3g counts" % tol, deciding)


class Doc:
    def __init__(self, name):
        self.name = name
        self.lines = show(name).split("\n")

    def find(self, pattern):
        found = [(i, m) for i, line in enumerate(self.lines, 1) for m in [re.search(pattern, line)] if m]
        if len(found) != 1:
            raise SystemExit("%s: %d matches for %r" % (self.name, len(found), pattern))
        return "%s:%d" % (self.name, found[0][0]), found[0][1]

    def cells(self, line):
        return [c.strip() for c in self.lines[line - 1].strip().strip("|").split("|")]

    def table(self, header, count):
        where, _ = self.find(header)
        start = int(where.split(":")[1]) + 2
        return [("%s:%d" % (self.name, i), self.cells(i)) for i in range(start, start + count)]


def draws(doc_readme, doc_plan, counts, st, deciding, label):
    n = st["draws"]
    sd = st["sample_sd"]
    where, m = doc_readme.find(r"\| Shift forecast, \+\.035 \| (\d+)/(\d+) \|")
    binomial(where, "forecast passes" + label, int(m[1]), int(m[2]), st["forecast_passing"], n, deciding)
    where, m = doc_readme.find(r"\| Planted control, \+\.035 \| (\d+)/(\d+) \|")
    binomial(where, "planted passes" + label, int(m[1]), int(m[2]), st["planted_passes"], 20, deciding)
    where, m = doc_readme.find(r"\| Agreed D, upper-tail p \| (\d+)/(\d+) \|")
    binomial(where, "agreed p hits" + label, int(m[1]), int(m[2]), 1 + st["hits"], n + 1, deciding)
    where, m = doc_readme.find(r"positive control produced mean D (\.\d+)")
    planted_sd = statistics.stdev([r["D"] for r in st["planted"]])
    near(where, "planted mean D" + label, m[1], st["planted_mean"], 4 * math.sqrt(2) * planted_sd / math.sqrt(20),
         deciding)
    where, _ = doc_plan.find(r"^\| 1342 \|")
    c = doc_plan.cells(int(where.split(":")[1]))
    exact(where, "varying lines" + label, c[0], st["varying_lines"], deciding)
    exact(where, "draws" + label, c[1], n, deciding)
    near(where, "null mean" + label, c[2], st["mean"], 4 * math.sqrt(2) * sd / math.sqrt(n), deciding)
    exact(where, "exact null SD" + label, c[3], st["exact_sd"], deciding)
    near(where, "sample SD" + label, c[4], st["sample_sd"], 4 * math.sqrt(2) * sd / math.sqrt(2 * n), deciding)
    density = math.exp(-2.326 ** 2 / 2) / math.sqrt(2 * math.pi) / sd
    near(where, "99th percentile" + label, c[5], st["q99"],
         4 * math.sqrt(2) * math.sqrt(0.99 * 0.01 / n) / density, deciding)
    where, _ = doc_plan.find(r"^\| \+\.035 \|")
    c = doc_plan.cells(int(where.split(":")[1]))
    binomial(where, "forecast passes" + label, int(c[1]), n, st["forecast_passing"], n, deciding)
    pbar = (int(c[1]) + st["forecast_passing"] + 1) / (2 * n + 2)
    near(where, "forecast share" + label, c[2], st["forecast_passing"] / n,
         4 * math.sqrt(2 * pbar * (1 - pbar) / n), deciding)
    exact(where, "forecast bar" + label, c[3], 0.97, deciding)
    add(where, "forecast outcome" + label, c[4],
        "Proceed to control" if st["forecast_passing"] >= 0.97 * n else "Stop",
        st["forecast_passing"] >= 0.97 * n, "gate", deciding)


def prose(counts, st, null_all):
    readme, plan = Doc("README.md"), Doc("plan.md")
    fam = counts["family"]
    pooled = fam["Pooled"]
    disagree = sum(v["disagree"] for v in counts["fifths"].values())
    slots = sum(v["slots"] for v in counts["fifths"].values())

    where, m = readme.find(r"\| Agreed D divided by aligned D \| ([\d.]+) \|")
    exact(where, "share", m[1], pooled["ratio"])
    where, m = readme.find(r"leaves ([\d.]+%) of the shift")
    exact(where, "share percent", m[1], 100 * pooled["ratio"])

    for (where, c), name in zip(readme.table(r"^\| Family \| Twin pairs", 4), (*FAMILIES, "Pooled")):
        got = fam[name]
        for cell, key, title in zip(c[1:], ("pairs", "all", "agreed", "D_all", "D_agreed", "ratio"),
                                    ("twin pairs", "memberships", "agreed", "all D", "agreed D", "ratio")):
            exact(where, "%s %s" % (name, title), cell, got[key])

    where, c = readme.table(r"^\| IT2a lines \| ZL3b", 1)[0]
    own = (counts["lines"]["IT2a"], counts["lines"]["ZL3b"], counts["lines"]["GC2a"], counts["common"],
           counts["aligned"], counts["no_drop"])
    for cell, value, title in zip(c, own, ("IT2a lines", "ZL3b lines", "GC2a lines", "common loci",
                                          "equal lengths", "no dropped slots")):
        exact(where, title, cell, value)

    for pattern, item, value in ((r"Of (\d+) interior slots", "interior slots", counts["interior_slots"]),
                                 (r"(\d+) hold an IT2a twin", "twin slots", slots),
                                 (r"agree at (\d+) of those slots", "agreed slots", slots - disagree),
                                 (r"The other (\d+) give", "disagreeing slots", disagree),
                                 (r"a disagreement rate of ([\d.]+%)", "disagreement rate", 100 * disagree / slots)):
        where, m = readme.find(pattern)
        exact(where, item, m[1], value)

    keys = ("slots", "disagree", "rate", "IT2a", "ZL3b", "GC2a", "three")
    for f, (where, c) in enumerate(readme.table(r"^\| Fifth \| Twin slots", 5)):
        got = counts["fifths"][str(f)]
        for cell, key in zip(c[1:], keys):
            exact(where, "fifth %d %s" % (f + 1, key), cell,
                  100 * got["disagree"] / got["slots"] if key == "rate" else got[key])
    for f, (where, c) in enumerate(readme.table(r"^\| Fifth \| ch/sh/other", 5)):
        for cell, family in zip(c[1:], FAMILIES):
            own = " / ".join(str(v) for v in counts["forms"][str(f)][family])
            add(where, "fifth %d %s forms" % (f + 1, family), cell, own, cell == own)

    rates = [v["disagree"] / v["slots"] for _, v in sorted(counts["fifths"].items())]
    where, _ = readme.find(r"The highest rate is in the first fifth")
    steps = [b - a for a, b in zip(rates, rates[1:])]
    add(where, "highest rate in fifth 1, no steady trend", "true", "fifth %d" % (rates.index(max(rates)) + 1),
        rates[0] == max(rates) and min(steps) < 0 < max(steps), "claim")
    where, _ = readme.find(r"than half of the common loci had unequal")
    unequal = 1 - counts["aligned"] / counts["common"]
    add(where, "unequal share above half", "> 0.5", "%.4f" % unequal, unequal > 0.5, "claim")

    where, c = readme.table(r"^\| Lines \| All D \| Agreed D", 1)[0]
    own = (counts["no_drop"], counts["no_drop_row"]["D_all"], counts["no_drop_row"]["D_agreed"],
           counts["no_drop_row"]["ratio"])
    for cell, value, title in zip(c, own, ("lines", "all D", "agreed D", "ratio")):
        exact(where, "no dropped slots " + title, cell, value)

    where, m = readme.find(r"Its expected shift was (\.\d+)")
    exact(where, "planted expected shift", m[1], st["p_move"] * st["gain_at_p1"])
    where, m = plan.find(r"contains (\d+) lines\. The agreed pool")
    exact(where, "aligned lines", m[1], counts["aligned"])
    where, m = plan.find(r"The agreed pool contains (\d+) twin")
    exact(where, "agreed memberships", m[1], pooled["agreed"])

    draws(readme, plan, counts, st, True, "")
    draws(readme, plan, counts, null_all, False, " (blind draws)")

    where, _ = readme.find(r"\*\*Supported under #1264")
    add(where, "call", "supported", st["call"], st["call"] == "supported", "rule")
    add(where, "gate: forecast at least 97%", ">=9700", st["forecast_passing"], st["forecast_passing"] >= 9700, "gate")
    add(where, "gate: control at least 18/20", ">=18", st["planted_passes"], st["planted_passes"] >= 18, "gate")


def same_cell(a, b):
    try:
        x, y = float(a), float(b)
    except ValueError:
        return a == b
    return math.isclose(x, y, rel_tol=1e-9, abs_tol=1e-9)


def tables(run, mutate):
    for name in CSVS:
        target = list(csv.reader(io.StringIO(show(name + ".csv"))))
        with open(os.path.join(run, "tables", name + ".csv"), newline="") as f:
            own = list(csv.reader(f))
        if mutate and name == "twins":
            own[1][5] = str(int(own[1][5]) + 1)
        cells = bad = 0
        for i in range(max(len(target), len(own))):
            a = target[i] if i < len(target) else []
            b = own[i] if i < len(own) else []
            for j in range(max(len(a), len(b))):
                x = a[j] if j < len(a) else "(missing)"
                y = b[j] if j < len(b) else "(missing)"
                cells += 1
                if not same_cell(x, y):
                    bad += 1
                    add("%s.csv:%d" % (name, i + 1), "column %d" % (j + 1), x, y, False, "1e-9", False)
        add(name + ".csv", "cells compared, mismatches", cells, bad, not bad, "1e-9", False)


def main():
    run, checks = sys.argv[1:3]
    mutate = "--mutate" in sys.argv
    with open(os.path.join(run, "counts.json")) as f:
        counts = json.load(f)
    with open(os.path.join(run, "null.json")) as f:
        st = json.load(f)
    with open(os.path.join(run, "null_blind.json")) as f:
        blind = json.load(f)
    if mutate:
        counts["family"]["Pooled"]["agreed"] += 1
    prose(counts, st, blind)
    tables(run, mutate)
    with open(checks, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["file_line", "item", "target", "own", "tolerance", "deciding", "result"])
        w.writerows(rows)
    decide = [r for r in rows if r[5] == "yes"]
    failed = [r for r in decide if r[6] == "FAIL"]
    other = [r for r in rows if r[5] == "no"]
    print("deciding %d, failed %d" % (len(decide), len(failed)))
    print("other %d, failed %d" % (len(other), sum(r[6] == "FAIL" for r in other)))
    for r in [r for r in rows if r[6] == "FAIL"][:15]:
        print(r)
    for r in other:
        if r[1].startswith("cells compared"):
            print(r[0], r[2], r[3])
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
