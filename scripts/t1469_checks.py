#!/usr/bin/env python3
"""Compare every T419b and F458 figure with the recount. Usage: t1469_checks.py (from the repo root)"""
import csv
import math
import re

SEEDS = 10
REPORT = "results/t419b/t419b.md"
FINDING = "findings.csv"

own = {}
for line in open("results/t1469/reviewed.tsv", encoding="utf-8"):
    row, name, mean, sd, lo, hi = line.rstrip("\n").split("\t")
    own[row, name] = (float(mean), float(sd), 3 if name in ("Q2", "Q4", "Q5") else SEEDS)

checks = []


def digits(text):
    return len(text.split(".")[1]) if "." in text else 0


def check(name, target, key, where, deciding, exact=False):
    mean, sd, n = own[key]
    half = .5 * 10 ** -digits(target)
    tol = half if exact or sd == 0 else 4 * sd * math.sqrt(1 + 1 / n) + half
    ok = abs(float(target) - mean) <= tol + 1e-9
    checks.append([name, target, f"{mean:.4f}", f"{tol:.4f}", "pass" if ok else "FAIL",
                   "yes" if deciding else "no", where])


def span(name, target, rows, stat, pick, where, deciding):
    row = pick(rows, key=lambda r: own[r, stat][0])
    check(name, target, (row, stat), where, deciding)


def row_name(cell):
    m = re.match(r"(\w+) in ZL ([AB]) lines", cell)
    if m:
        return f"{m[1]} {m[2]}"
    m = re.match(r"Voynich (ZL|IT) ([AB])", cell)
    if m:
        return f"Voynich {m[1]} {m[2]}"
    return cell.split()[0]


for number, line in enumerate(open(REPORT, encoding="utf-8"), 1):
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    where = f"{REPORT}:{number}"
    if len(cells) == 12 and cells[1].isdigit():
        row = row_name(cells[0])
        for stat, value in zip(("tokens", "bodies", "closers", "H"), cells[1:5]):
            check(f"{row} {stat}", value, (row, stat), where, True, exact=True)
        check(f"{row} R", cells[5], (row, "R"), where, True)
        check(f"{row} Q3", cells[6], (row, "Q3"), where, True)
        for stat, value in zip(("Q2", "Q4", "Q5"), cells[7].split("/")):
            check(f"{row} {stat}", value.strip(), (row, stat), where, False)
        check(f"{row} breadth", cells[8], (row, "breadth"), where, True)
        for column, cell in zip(("next", "prev", "page"), cells[9:12]):
            bits, z = re.match(r"([+-][\d.]+) \(([-\d.]+)\)", cell).groups()
            check(f"{row} {column} bits", bits, (row, f"{column}_bits"), where, False)
            check(f"{row} {column} z", z, (row, f"{column}_z"), where, False)
    elif len(cells) == 8 and cells[0] in ("A", "B"):
        lay = cells[0]
        natural = [f"{n} {lay}" for n in ("Latin", "Italian", "German")]
        check(f"free plant R {lay}", cells[1], (f"plant free {lay}", "R"), where, True)
        check(f"half plant R {lay}", cells[2], (f"plant half {lay}", "R"), where, False)
        check(f"class plant Q3 {lay}", cells[3], (f"plant class {lay}", "Q3"), where, True)
        check(f"no-class plant Q3 {lay}", cells[4], (f"plant noclass {lay}", "Q3"), where, True)
        span(f"lowest natural R {lay}", cells[5], natural, "R", min, where, True)
        span(f"lowest natural Q3 {lay}", cells[6], natural, "Q3", min, where, True)

line458 = next(n for n, line in enumerate(open(FINDING, encoding="utf-8"), 1)
               if line.startswith("F458,"))
where = f"{FINDING}:{line458}"
vA, vB = ["Voynich ZL A", "Voynich IT A"], ["Voynich ZL B", "Voynich IT B"]
voynich = vA + vB
natural = [f"{n} {lay}" for lay in "AB" for n in ("Latin", "Italian", "German")]
for name, target, rows, stat, pick, deciding in (
        ("R A low", ".15", vA, "R", min, True), ("R A high", ".16", vA, "R", max, True),
        ("R B low", ".22", vB, "R", min, True), ("R B high", ".22", vB, "R", max, True),
        ("natural R low", ".43", natural, "R", min, True),
        ("natural R high", ".50", natural, "R", max, True),
        ("Timm R", ".23", ["Timm"], "R", min, True), ("Naibbe R", ".27", ["Naibbe"], "R", min, True),
        ("breadth low", ".61", voynich, "breadth", min, True),
        ("breadth high", ".73", voynich, "breadth", max, True),
        ("natural breadth low", ".24", natural, "breadth", min, True),
        ("natural breadth high", ".27", natural, "breadth", max, True),
        ("class share low", ".58", voynich, "Q3", min, True),
        ("class share high", ".76", voynich, "Q3", max, True),
        ("natural class share low", ".38", natural, "Q3", min, True),
        ("natural class share high", ".47", natural, "Q3", max, True),
        ("Timm class share", ".75", ["Timm"], "Q3", min, True),
        ("Naibbe class share", ".57", ["Naibbe"], "Q3", min, True),
        ("free plant", ".000", ["plant free A", "plant free B"], "R", max, True),
        ("class plant", "1.22", ["plant class A", "plant class B"], "Q3", min, True),
        ("no-class plant low", ".36", ["plant noclass A", "plant noclass B"], "Q3", min, True),
        ("no-class plant high", ".38", ["plant noclass A", "plant noclass B"], "Q3", max, True),
        ("MM R low", ".19", voynich, "R_mm", min, False),
        ("MM R high", ".25", voynich, "R_mm", max, False),
        ("MM natural R low", ".51", natural, "R_mm", min, False),
        ("MM natural R high", ".59", natural, "R_mm", max, False),
        ("MM class share low", ".50", voynich, "Q3_mm", min, False),
        ("MM class share high", ".68", voynich, "Q3_mm", max, False),
        ("MM natural class share low", ".34", natural, "Q3_mm", min, False),
        ("MM natural class share high", ".42", natural, "Q3_mm", max, False),
        ("last-glyph share low", ".79", voynich, "last_share", min, False),
        ("last-glyph share high", ".90", voynich, "last_share", max, False)):
    span(f"F458 {name}", target, rows, stat, pick, where, deciding)

# The reviewed code's control and reading rules, on the recount's means.
for lay in "AB":
    nat = [f"{n} {lay}" for n in ("Latin", "Italian", "German")]
    low_r = min(own[r, "R"][0] for r in nat)
    low_q = min(own[r, "Q3"][0] for r in nat)
    none = own[f"plant noclass {lay}", "Q3"][0]
    half = own[f"plant half {lay}", "R"][0]
    passed = (own[f"plant free {lay}", "R"][0] <= .05 and own[f"plant class {lay}", "Q3"][0] >= .8
              and none < low_q)
    checks.append([f"controls {lay}", "pass", "pass" if passed else "FAIL", "",
                   "pass" if passed else "FAIL", "yes", f"{REPORT} controls table"])
    for tag in ("ZL", "IT"):
        r, q = own[f"Voynich {tag} {lay}", "R"][0], own[f"Voynich {tag} {lay}", "Q3"][0]
        body = ("fixed by the body" if r >= low_r else
                "free of the body" if r <= half else "partly set by the body")
        classes = "n/a" if r <= half else ("declension-like classes" if q >= low_q else
                                          "no shared classes" if q <= none else "between")
        call = f"{body}; {classes}"
        want = "partly set by the body; declension-like classes"
        checks.append([f"call {tag} {lay}", want, call, "", "pass" if call == want else "FAIL",
                       "yes", f"{REPORT} verdict line"])

with open("results/t1469/checks.csv", "w", newline="", encoding="utf-8") as f:
    out = csv.writer(f, lineterminator="\n")
    out.writerow(["name", "T419", "recount", "tolerance", "pass", "deciding", "where"])
    out.writerows(checks)

for flag in ("yes", "no"):
    group = [c for c in checks if c[5] == flag]
    print(f"deciding={flag}: {sum(c[4] == 'pass' for c in group)}/{len(group)} pass")
    for c in group:
        if c[4] != "pass":
            print("  FAIL", c[0], "T419", c[1], "recount", c[2], "tol", c[3], c[6])
