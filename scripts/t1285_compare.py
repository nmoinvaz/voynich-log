"""Compare the recount to T739. Only this step reads earlier outputs."""
from pathlib import Path
from math import fsum, sqrt
import csv
import json
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t1285_audit import DESIGNS, fields, criteria, LINES
from t1285_units import ROOT, TARGETS
from t1285_sim import units, PAIRS
from collections import Counter

BASE = ROOT / "results/t739"
DATA = Path(sys.argv[1])
checks = []


def compare(source, key, original, measured, tolerance=0, deciding=False):
    if isinstance(original, str):
        passed = original == measured
    else:
        passed = abs(original - measured) <= tolerance
    checks.append((source, key, original, measured, tolerance,
                   "deciding" if deciding else "context", "match" if passed else "diff"))


def rate(source, key, original, actual, denominator, deciding):
    p = actual / denominator
    se = sqrt(p*(1-p)/denominator)
    compare(source, key, original, actual, 3*se*denominator, deciding)


def row(line):
    return json.loads((DATA / f"{line}.json").read_text())


def original(line):
    if line == 59:
        name = "real_base.json"
    elif line >= 65:
        name = "regate.json"
    else:
        name = f"sweep_{(line-17)%4}.json"
    file = BASE / name
    index = (line-17)//4 if line <= 32 else max(0, line-65)
    text = file.read_text()
    locations = [i for i, s in enumerate(text.splitlines(), 1) if '"label":' in s]
    return json.loads(text)[index], f"results/t739/{name}:{locations[index]}"


def inspect(line):
    data = row(line)
    old, loc = original(line)
    src = f"results/t739/t739.md:{line}"
    cols = fields(line)
    grid = line < 33
    post = line >= 65
    compare(src, "label", cols[0], data["label"], deciding=grid)
    compare(src, "pairs", int(cols[1]), data["pairs"], deciding=grid)
    compare(src, "E", cols[2], f"{data['E']:.2f}", deciding=grid)
    compare(loc, "pages", old["pages"], data["pages"], deciding=grid)
    compare(loc, "pairs", old["pairs"], data["pairs"])
    compare(loc, "cut", old["cut"], data["cut"], deciding=grid)
    compare(loc, "goal", old["goal"], data["goal"], deciding=grid)
    compare(loc, "null sd", old["null_sd"], data["null_sd"], 3*data["sd_se"])
    if grid:
        compare(loc, "target", old["target"], TARGETS[line-17], deciding=True)
        compare(src, "printed sd", cols[3], f"{data['null_sd']:.2f}")
        means = fields(line+21)
        ref = f"results/t739/t739.md:{line+21}"
        compare(ref, "E", means[0], f"{data['E']:.2f}", deciding=True)
        compare(ref, "scaled E", means[3], f"{1.37*data['E']:.2f}", deciding=True)
        for i, design in enumerate(DESIGNS[:2]):
            compare(ref, design+" achieved", means[i+1], f"{data[design]['mean_planted']:.2f}")
    if not post:
        for k, x in enumerate(("cut", "goal")):
            compare(src, x, int(cols[3+int(grid)+k]), data[x], deciding=grid)
    for i, design in enumerate(DESIGNS):
        d = data[design]
        for key in ("detect", "fp200", "size"):
            n = 1 if key == "size" else 200
            count = 10000 if n == 1 else 200
            value = d[key]
            p = value / n
            tol = 3*n*sqrt(p*(1-p)/count)
            compare(loc, f"{design} {key}", old[key][design], value, tol, grid)
        compare(loc, design+" completed", old["completed"][design], d["completed"])
        if design == "midp":
            mid_line = int(loc.rsplit(":", 1)[1])+20
            compare(loc.rsplit(":", 1)[0]+f":{mid_line}", "unused midp accumulator vs attained", old["mean_planted"][design],
                    d["mean_planted"], 3*d["mean_se"])
        else:
            compare(loc, design+" achieved", old["mean_planted"][design],
                    d["mean_planted"], 3*d["mean_se"])
        if post and i != 1:
            continue
        shown = cols[4 if post else (6 if grid else 5)+i]
        k = int(shown.split()[0])
        rate(src, design+" hits", k, d["detect"], 200, grid)
        if grid or post:
            compare(src, design+" pct", shown.split()[1], f"({d['detect']/2:.0f}%)")
        if grid:
            short, long = cols[9+i].split()
            rate(src, design+" short FP", int(short), d["fp200"], 200, True)
            compare(src, design+" printed FP", long, f"({d['size']:.3f})")
    if post:
        label = data["label"].split()
        book, edition = label[:2]
        prior = ROOT / f"results/{book.lower()}/gate_{edition}.json"
        item = json.loads(prior.read_text())
        if book == "T736":
            item = next(r for r in item if r["group"] == label[2])
        before = "testable" if item["testable"] else "untestable"
        saved = f"{book}: {before}"
        if "plant" in cols[3]:
            saved += f" (plant {item['target']}, cut {item['cut']})"
        compare(src, "prior gate", cols[3], saved)
        compare(src, "new gate", cols[5], "testable" if data["binomial"]["detect"] >= 160
                else "untestable")
        compare(src, "printed FP", cols[6], f"{data['binomial']['size']:.3f}")


for line in [*range(17, 33), 59, *range(65, 83)]:
    inspect(line)
grid = sorted([row(i) for i in range(17, 33)], key=lambda x: x["E"])
best = []
for i, design in enumerate(DESIGNS):
    src = f"results/t739/t739.md:{9+i}"
    label, maximum, drop, rise, crossing, ok = fields(9+i)
    hits = [r[design]["detect"] for r in grid]
    peak = max(grid, key=lambda r: r[design]["size"])
    fp = peak[design]["size"]
    d, r, e, passes = criteria(hits, [x["E"] for x in grid], fp)
    compare(src, f"{label} max FP at L{peak['line']}", float(maximum), fp,
            3*sqrt(fp*(1-fp)/10000))
    changes = [(b-a)/2 for a, b in zip(hits, hits[1:])]
    for key, value, delta in [("drop", drop, -d), ("rise", rise, r)]:
        j = changes.index(delta)
        tol = sum(300*sqrt(p*(1-p)/200) for p in (hits[j]/200, hits[j+1]/200))
        compare(src, f"{key} L{17+j}-{18+j}", float(value), abs(delta), tol)
    compare(src, "crossing", crossing, f"{e:.1f}")
    compare(src, "passes", ok, "yes" if passes else "no", deciding=True)
    if passes:
        best.append((e, design))
compare("results/t739/t739.md:3", "recommendation", LINES[2].split("**")[1],
        min(best)[1] if best else "none passes", deciding=True)


# The report prose contains claims beyond the comparison of the three designs.
for index, percent in [(0, 14), (7, 67), (11, 86), (12, 98)]:
    item = grid[index]
    compare("results/t739/t739.md:88", f"binomial percent L{item['line']}", percent,
            round(item["binomial"]["detect"]/2))
for design in ("fixed", "midp"):
    for r in grid:
        hits = r[design]["detect"]
        if hits not in (0, 200):
            compare("results/t739/t739.md:86", f"{design} failures L{r['line']}",
                    hits, 200-r[design]["completed"])
compare("results/t739/t739.md:87", "midp above .055", 4,
        sum(r["midp"]["size"] > .055 for r in grid))
compare("results/t739/t739.md:89", "mean at E 3.9", 5.83, grid[0]["binomial"]["mean_planted"])
compare("results/t739/t739.md:89", "scaled E 3.9", "5.36", f"{1.37*grid[0]['E']:.2f}")
for scope in [("fixed", "binomial"), DESIGNS]:
    short = [r[d]["fp200"] for r in grid for d in scope]
    compare("results/t739/t739.md:90", f"min FP {len(scope)} designs", 2, min(short))
    compare("results/t739/t739.md:90", f"max FP {len(scope)} designs", 15, max(short))
post = [row(i) for i in range(65, 83)]
compare("results/t739/t739.md:91", "now untestable", 18,
        sum(r["binomial"]["detect"] < 160 for r in post))
compare("results/t739/t739.md:91", "previously testable", 8,
        sum(": testable" in fields(i)[3] for i in range(65, 83)))
compare("results/t739/t739.md:92", "last expectation", "123.6", f"{grid[-1]['E']:.1f}")
maximum = max(x["binomial"]["size"] for x in grid)
compare("findings.csv:830", "original upper bound holds", True, maximum <= .050)
compare("findings.csv:830", "corrected maximum", .0502, maximum)
compare("findings.csv:830", "corrected detection at E 4.93", 28.5,
        grid[2]["binomial"]["detect"]/2)
compare("findings.csv:830", "fixed percent L23", 1, grid[6]["fixed"]["detect"]/2)
compare("findings.csv:830", "fixed percent L24", 100, grid[7]["fixed"]["detect"]/2)
compare("findings.csv:830", "peak midp FP", "0.070", f"{max(x['midp']['size'] for x in grid):.3f}")

# Reconstruct the original binary accumulation as a check on decimal ties.
for line, _, _, pages in units(Path(sys.argv[3])):
    partial = [0.] * len(PAIRS)
    for key in sorted(pages):
        a, b = map(Counter, zip(*pages[key]))
        for i, (x, y) in enumerate(PAIRS):
            partial[i] += a[x]*b[y]/len(pages[key])
    old, loc = original(line)
    compare(loc.rsplit(":", 1)[0]+":"+str(int(loc.split(":")[1])+3),
            "E reviewed accumulation", old["E"], fsum(partial))
    compare(f"results/t739/t739.md:{line}", "E reviewed display",
            fields(line)[2], f"{fsum(partial):.2f}")

with Path(sys.argv[2]).open("w", newline="") as f:
    writer = csv.writer(f, lineterminator="\n")
    writer.writerow(["original_file_and_row", "field", "original", "recount", "tolerance",
                     "role", "result"])
    writer.writerows(checks)
failed = sum(c[-1] == "diff" and c[-2] == "deciding" for c in checks)
print(len(checks), "checks,", failed, "deciding differences")
