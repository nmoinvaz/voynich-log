#!/usr/bin/env python3
"""Compare F805 and T717's tables with the T1495 recount. Usage: t1495_check.py REPO WORK OUT"""
import csv
import math
import subprocess
import sys
from pathlib import Path

REPO, WORK, OUT = map(Path, sys.argv[1:4])
INVENTORY = ("physical", "nolast", "split", "unknown", "short", "final", "main")
REVERTS = {
    "readable": ("a word is readable only if it is all a-z", "only '?' made a word unreadable"),
    "split": ("split: the next line's first word looks like a tail (unattested inside lines, or joined form"
              " commoner); that first word is also dropped from its line", "last+next-first attested"),
    "drop": ("a guessed tail word is removed from its own line before lengths are counted", "kept"),
    "unknown": ("unknown: only the next line's first word unreadable; other unreadable words are omitted",
                "any unreadable word drops the line"),
    "paragraph": ("a paragraph also opens at <%> or an @ locus and ends at the block end", "only <$> ends one"),
    "gcmap": ("GC2a is mapped to EVA with T442's table before counting", "raw v101 characters"),
    "ownlang": ("each reading's inventory takes $L from its own headers", "ZL's headers"),
    "stream": ("bootstrap draws are numpy default_rng(663)", "Python random.Random(663)"),
    "calseed": ("calibration shuffles use Random(717)", "Random(663)"),
    "secsd": ("section groups are standardized by the hand cell's SD", "the group's own SD"),
}


def tsv(path):
    with open(path) as f:
        return list(csv.DictReader(f, delimiter="\t"))


def load(name):
    d = WORK / name
    cells = {(r["reading"], r["lang"], r["hand"], r["group"]): r for r in tsv(d / "cells.tsv")}
    return {"cells": cells, "cal": tsv(d / "calibration.tsv")[0], "calls": tsv(d / "calls.tsv"),
            "calcells": tsv(d / "calibration_cells.tsv"), "inv": tsv(d / "inventory.tsv"),
            "pooled": tsv(d / "pooled.tsv")}


def zl(run, hand, group="*"):
    lang = "A" if hand == "1" else "B"
    return run["cells"].get(("ZL3b", lang, hand, group))


def passing(run, reading):
    return "+".join(h for (rd, lang, h, g), c in run["cells"].items()
                    if rd == reading and g == "*" and int(c["hits"]) >= 16) or "none"


def values(run):
    """name -> (value, standard error or None) for every checked quantity."""
    v = {}
    for h in "1235":
        c = zl(run, h)
        for key, col in (("lines", "lines"), ("D", "mean"), ("low", "low"), ("high", "high"),
                         ("gate hits", "hits"), ("null SD", "null_sd")):
            if c:
                se = float(c["se_" + col]) if col in ("low", "high") else None
                v[f"ZL hand {h} {key}"] = (float(c[col]), se)
    for name, hand, group in (("ZL hand 1 herbal A D", "1", "H"), ("ZL hand 3 S pages D", "3", "S")):
        if c := zl(run, hand, group):
            v[name] = (float(c["mean"]), None)
    for h in "23":
        v[f"ZL hand {h} plant in null SD"] = (0.13 / float(zl(run, h)["null_sd"]), None)
    for r in run["pooled"]:
        if r["reading"] == "ZL3b":
            v[f"ZL {r['lang']} pooled final D"] = (float(r["standardized_d"]), None)
            v[f"ZL {r['lang']} planted shift"] = (float(r["standardized_d"]) / 2, None)
    for reading in ("IT2a", "GC2a"):
        lang_hand = (("A", "1"), ("B", "2"), ("B", "3"))
        for lang, h in lang_hand:
            v[f"{reading} hand {h} gate hits"] = (float(run["cells"][reading, lang, h, "*"]["hits"]), None)
    for reading in ("ZL3b", "IT2a", "GC2a"):
        v[f"{reading} hands passing the gate"] = (passing(run, reading), None)
    for r in run["calls"]:
        v[f"{r['reading']} call"] = (r["call"], None)
    v["section groups passing the gate"] = (
        sum(int(c["hits"]) >= 16 for k, c in run["cells"].items() if k[3] != "*"), None)
    v["ZL hands 1-3 with interval above 0"] = (sum(float(zl(run, h)["low"]) > 0 for h in "123"), None)
    cal = run["cal"]
    v["calibration draws"] = (float(cal["draws"]), None)
    v["calibration mean"] = (float(cal["mean"]), float(cal["se_mean"]))
    v["calibration variance"] = (float(cal["variance"]), float(cal["se_variance"]))
    v["calibration largest cell mean in SE"] = (
        max(abs(float(r["mean_in_se"])) for r in run["calcells"]), None)
    v["ZL B final lines left out (f115r)"] = (
        float(next(r for r in run["inv"] if (r["reading"], r["lang"]) == ("ZL3b", "B"))["final_omitted"]), None)
    return v


# name, target as printed, kind, deciding
TARGETS = [
    ("ZL hand 1 lines", "132", "exact", 1), ("ZL hand 2 lines", "139", "exact", 1),
    ("ZL hand 3 lines", "257", "exact", 1), ("ZL hand 5 lines", "11", "exact", 1),
    ("ZL B final lines left out (f115r)", "13", "exact", 1),
    ("ZL hand 1 D", "0.474", "exact", 1), ("ZL hand 2 D", "0.207", "exact", 1),
    ("ZL hand 3 D", "0.310", "exact", 1), ("ZL hand 5 D", "-0.354", "exact", 1),
    ("ZL hand 1 herbal A D", "0.477", "exact", 1), ("ZL hand 3 S pages D", "0.324", "exact", 1),
    ("ZL hand 1 low", "0.298", "boot", 1), ("ZL hand 1 high", "0.653", "boot", 1),
    ("ZL hand 2 low", "0.023", "boot", 1), ("ZL hand 2 high", "0.378", "boot", 1),
    ("ZL hand 3 low", "0.191", "boot", 1), ("ZL hand 3 high", "0.416", "boot", 1),
    ("ZL hands 1-3 with interval above 0", "3", "exact", 1),
    ("ZL A pooled final D", "0.46484", "exact", 0),
    ("ZL B pooled final D", "0.26525", "exact", 0),
    ("ZL A planted shift", "0.23", "exact", 1), ("ZL B planted shift", "0.13", "exact", 1),
    ("ZL hand 1 gate hits", "16", "gate", 1), ("ZL hand 2 gate hits", "8", "gate", 1),
    ("ZL hand 3 gate hits", "12", "gate", 1),
    ("ZL hand 2 null SD", "0.086", "exact", 1), ("ZL hand 3 null SD", "0.066", "exact", 1),
    ("ZL hand 2 plant in null SD", "1.5", "exact", 1), ("ZL hand 3 plant in null SD", "2.0", "exact", 1),
    ("ZL3b hands passing the gate", "1", "exact", 1), ("IT2a hands passing the gate", "1", "exact", 1),
    ("GC2a hands passing the gate", "none", "exact", 1), ("section groups passing the gate", "0", "exact", 1),
    ("ZL3b call", "untestable", "exact", 1),
    ("IT2a call", "untestable", "exact", 0), ("GC2a call", "untestable", "exact", 0),
    ("IT2a hand 1 gate hits", "17", "gate", 0), ("IT2a hand 2 gate hits", "8", "gate", 0),
    ("IT2a hand 3 gate hits", "13", "gate", 0), ("GC2a hand 1 gate hits", "11", "gate", 0),
    ("calibration draws", "3000", "exact", 1), ("calibration mean", "0.028", "boot", 1),
    ("calibration variance", "0.998", "boot", 1), ("calibration largest cell mean in SE", "3.14", "exact", 0),
]


def shown(x, target):
    if isinstance(x, str):
        return x
    places = len(target.partition(".")[2])
    return f"{x:.{places}f}"


def judge(target, got, se, kind):
    """(tolerance text, passed)."""
    half = 0.5 * 10 ** -len(target.partition(".")[2])
    if kind == "exact":
        return "exact", shown(got, target) == target
    if kind == "gate":
        t, n = int(target), 20
        if int(got) in (0, n) or t in (0, n):
            p = (t + got + 1) / (2 * n + 2)
        else:
            p = got / n
        tol = 4 * math.sqrt(2) * n * math.sqrt(p * (1 - p) / n) + 0.5
    else:
        tol = 4 * math.sqrt(2) * se + half
    return f"{tol:.4f}", abs(got - float(target)) <= tol


def write(name, header, rows):
    with open(OUT / name, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def md_rows(path, ncols, first="ZL3b-A"):
    out = []
    for n, line in enumerate(path.read_text().splitlines(), 1):
        f = [x.strip() for x in line.split("|")[1:-1]]
        if len(f) == ncols and f[0][:4] in ("ZL3b", "IT2a", "GC2a") and f[1] in "1235":
            out.append((n, f))
    return out


def table_checks(code):
    """Every row of T717's score and gate tables, at its printed digits."""
    specs = (("results/t717/scores.md", 12, ((4, "pages"), (5, "lines"), (6, "mean"), (7, "low"),
                                             (8, "high"), (9, "null_sd"))),
             ("results/t717/gate.md", 12, ((3, "pages"), (4, "lines"), (7, "unplanted"), (8, "min_low"),
                                           (9, "max_low"), (10, "hits"))))
    rows = []
    for name, ncols, cols in specs:
        for n, f in md_rows(REPO / name, ncols):
            if name.endswith("gate.md") and f[5] not in ("+0.23", "+0.13"):
                continue
            reading, lang = f[0].split("-")
            cell = code["cells"][reading, lang, f[1], f[2]]
            for i, col in cols:
                target = f[i].lstrip("+")
                got = shown(float(cell[col]), target)
                rows.append((f"{name}:{n}", f"{f[0]} hand {f[1]} {f[2]} {col}", target, got,
                             int(got == target)))
    calcells = {(r["reading"], r["lang"], r["hand"]): r for r in code["calcells"]}
    for n, f in md_rows(REPO / "results/t717/gate.md", 9):
        reading, lang = f[0].split("-")
        cell, cal = code["cells"][reading, lang, f[1], "*"], calcells[reading, lang, f[1]]
        for i, source, col in ((2, cell, "pages"), (3, cell, "lines"), (4, cell, "word_sd"),
                               (5, cell, "null_sd"), (6, cal, "mean"), (7, cal, "variance"),
                               (8, cal, "mean_in_se")):
            target = f[i].lstrip("+")
            got = shown(float(source[col]), target)
            rows.append((f"results/t717/gate.md:{n}", f"{f[0]} hand {f[1]} calibration {col}", target,
                         got, int(got == target)))
    inv = {f"{r['reading']}-{r['lang']}": r for r in code["inv"]}
    for name, cols in (("results/t667/tables.md", INVENTORY),
                       ("results/t717/scores.md", ("main", "final", "main_assigned", "final_assigned",
                                                   "main_omitted", "final_omitted"))):
        for n, line in enumerate((REPO / name).read_text().splitlines(), 1):
            f = [x.strip() for x in line.split("|")[1:-1]]
            if len(f) == len(cols) + 1 and f[0] in inv and all(x.isdigit() for x in f[1:]):
                for target, col in zip(f[1:], cols):
                    got = inv[f[0]][col]
                    rows.append((f"{name}:{n}", f"{f[0]} {col} lines", target, got, int(got == target)))
    return rows


def main():
    code, first = load("code"), load("first")
    cv, fv = values(code), values(first)
    rows, failed = [], []
    for name, target, kind, deciding in TARGETS:
        got, se = cv[name]
        tol, ok = judge(target, got, se, kind)
        fgot, fse = fv.get(name, (None, None))
        fok = fgot is not None and judge(target, fgot, fse, kind)[1]
        rows.append((name, target, shown(got, target), tol, "yes" if ok else "no", deciding,
                     "" if fgot is None else shown(fgot, target), "yes" if fok else "no"))
        if not ok:
            failed.append(name)
    files = subprocess.run(["git", "-C", str(REPO), "show", "--name-only", "--format=", "49029149"],
                           capture_output=True, text=True, check=True).stdout.split()
    ok = ("results/t717/plan.md" in files and "results/t717/gate.md" in files
          and not any("scores" in f or "score." in f or "calls" in f for f in files))
    rows.append(("49029149 holds plan and gate, no scores", "yes", "yes" if ok else "no", "exact",
                 "yes" if ok else "no", 0, "", ""))
    write("checks.csv", ("name", "T717", "recount", "tolerance", "pass", "deciding",
                         "first_blind", "first_pass"), rows)
    tables = table_checks(code)
    write("tables.csv", ("source", "name", "T717", "recount", "match"), tables)

    unstated = []
    names = [t[0] for t in TARGETS if t[3]]
    for key, (step, open_choice) in REVERTS.items():
        rv = values(load("revert_" + key))
        changed, breaks = [], []
        for name, target, kind, deciding in TARGETS:
            got, se = rv.get(name, (None, None))
            base = cv[name][0]
            if got is None:
                changed.append(f"{name}: missing")
                continue
            if shown(got, target) != shown(base, target):
                changed.append(f"{name} {shown(base, target)}->{shown(got, target)}")
                if deciding and not judge(target, got, cv[name][1], kind)[1]:
                    breaks.append(name)
        unstated.append((key, step, open_choice, len(changed), len(breaks), "; ".join(changed) or "none"))
    write("unstated.csv", ("step", "T717_code", "plan_choice", "values_changed", "deciding_failures",
                           "effect_when_reverted_alone"), unstated)
    deciding = [r for r in rows if r[5] == 1]
    print(f"deciding {sum(r[4] == 'yes' for r in deciding)}/{len(deciding)} pass;"
          f" all {sum(r[4] == 'yes' for r in rows)}/{len(rows)};"
          f" first blind {sum(r[7] == 'yes' for r in deciding)}/{len(deciding)} deciding")
    print(f"table values {sum(r[4] for r in tables)}/{len(tables)} identical")
    print("failed:", failed or "none")
    print("deciding names:", len(names))


main()
