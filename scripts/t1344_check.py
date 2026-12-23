"""T1344: compare T689's report, plan and F798 with the recount.

Usage: t1344_check.py RECOUNT_DIR OUT.csv   RECOUNT_DIR holds counts, cells, draws, loqo and se .json
"""
import csv
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
src, out = Path(sys.argv[1]), Path(sys.argv[2])
R = {k: json.loads((src / f"{k}.json").read_text()) for k in ("counts", "cells", "draws", "loqo", "se")}
report = (ROOT / "results/t689/t689.md").read_text()
plan = (ROOT / "results/t689/plan.md").read_text()
rows = []


def add(name, target, own, tol, deciding, ok=None):
    if ok is None:
        ok = abs(target - own) <= tol + 1e-12 if isinstance(tol, float) else target == own
    rows.append([name, target, own, f"{tol:.4f}" if isinstance(tol, float) else tol, "yes" if deciding else "no",
                 "pass" if ok else "FAIL"])


def table(text, heading):
    part = text.split(heading, 1)[1].split("\n## ", 1)[0].split("\n### ", 1)[0]
    lines = [l for l in part.splitlines() if l.startswith("|")]
    return [[c.strip() for c in l.strip("|").split("|")] for l in lines[2:]]


def sd(key, kind):
    return R["se"][key][kind]


def tol(key, kind, half):
    return 4 * math.sqrt(2) * sd(key, kind) + half


def count_tol(k):
    p = (k + 1) / 22
    return 4 * math.sqrt(2) * math.sqrt(20 * p * (1 - p)) + .5


def positives(key, item):
    return sum(bool(d[item]["pos"]) for d in R["draws"][key])


def num(x):
    return int(x.replace(",", ""))


for cells in table(plan, "## Data and hands"):
    reading, name = cells[0], cells[1]
    m = re.match(r"hand (\d), ([AB])", name)
    mine = R["counts"][f"{reading} {m[1]}/{m[2]}"]
    for k, v in zip(("pages", "words", "lines", "pairs"), cells[2:]):
        add(f"{reading} {m[1]}/{m[2]} {k}", num(v), mine[k], "exact", m[1] in "123" and m[2] == ("A" if m[1] == "1" else "B"))
none = R["counts"]["ZL3b nohand"]
add("ZL3b no-hand words (plan)", 459, none["words"], "exact", False)
add("ZL3b no-hand lines (plan)", 45, none["lines"], "exact", False)

for reading in ("ZL3b", "IT2a"):
    for c in table(report, f"## {reading}: item 1"):
        key = f"{reading} {c[0]}"
        mine, deciding = R["cells"][key]["item1"], c[3] == "yes"
        add(f"{key} item1 words", num(c[1]), R["counts"][key]["words"], "exact", deciding)
        add(f"{key} item1 pairs", num(c[2]), R["counts"][key]["pairs"], "exact", deciding)
        add(f"{key} item1 scored", c[3], "yes" if R["counts"][key]["pairs"] >= 4000 else "below floor", "exact", deciding)
        best, bits = c[5].split()
        add(f"{key} item1 best cell", best, f"a{mine['a']}b{mine['b']}", "exact", False)
        add(f"{key} item1 positive", c[6], "yes" if mine["pos"] else "no", "exact", deciding)
        if deciding:
            add(f"{key} item1 gain", float(c[4]), round(mine["gain"], 4), tol(key, "gain", .005), True)
            add(f"{key} item1 best bits", float(bits), round(mine["bits"], 4), tol(key, "bits", .0005), False)
            k, own = int(c[7].split("/")[0]), positives(key, "item1")
            add(f"{key} item1 draws positive", k, own, count_tol(own), True)
        else:
            add(f"{key} item1 gain", float(c[4]), round(mine["gain"], 4), .005, False)
            add(f"{key} item1 best bits", float(bits), round(mine["bits"], 4), .0005, False)
    for c in table(report, f"## {reading}: item 3"):
        key = f"{reading} {c[0]}"
        mine, deciding = R["cells"][key]["item3"], key.split()[1] in ("1/A", "2/B", "3/B")
        add(f"{key} item3 positive", c[3], "yes" if mine["pos"] else "no", "exact", deciding)
        add(f"{key} item3 z", float(c[1]), round(mine["z"], 4), tol(key, "z", .005) if deciding else .005, deciding)
        add(f"{key} item3 reverse z", float(c[2]), round(mine["rz"], 4), tol(key, "rz", .005) if deciding else .005, False)
        if deciding:
            k, own = int(c[4].split("/")[0]), positives(key, "item3")
            add(f"{key} item3 draws positive", k, own, count_tol(own), True)

    calls = {}
    for item in ("item1", "item3"):
        gated = [h for h in ("1/A", "2/B", "3/B") if positives(f"{reading} {h}", item) >= 16]
        pos = [h for h in gated if R["cells"][f"{reading} {h}"][item]["pos"]]
        calls[item[-1]] = ("untestable" if len(gated) < 2 else "shared" if len(pos) == len(gated)
                           else "one hand's" if len(pos) == 1 else "mixed")
    part = report.split(f"## {reading}: item 3", 1)[1]
    for c in table(part, "### Exploratory call"):
        add(f"{reading} item{c[0]} exploratory call", c[2], calls[c[0]], "exact", True)

    part = report.split(f"## {reading}: leave one quire out", 1)[1].split("\n## ", 1)[0]
    for c in [[x.strip() for x in l.strip("|").split("|")] for l in part.splitlines() if re.match(r"\| \d", l)]:
        key = f"{reading} {c[0]}"
        cuts = {k.split()[2]: v for k, v in R["loqo"].items() if k.startswith(key + " ")}
        add(f"{key} quires", int(c[1]), len(cuts), "exact", False)
        for col, item, field, kind, name in ((2, "item1", "gain", "gain", "gain"), (4, "item3", "z", "z", "z")):
            lo, hi = map(float, c[col].split(" to "))
            values = [v[item][field] for v in cuts.values()]
            add(f"{key} drop-quire {name} min", lo, round(min(values), 4), tol(key, kind, .005), False)
            add(f"{key} drop-quire {name} max", hi, round(max(values), 4), tol(key, kind, .005), False)
            flips = [q for q, v in cuts.items() if v[item]["pos"] != R["cells"][key][item]["pos"]]
            add(f"{key} quires flipping item{item[-1]}", c[col + 1], ", ".join(sorted(flips)) or "none", "exact", False)

pooled = {"ZL3b": ((".848", ".541"), ("a2b1", "a1b1"), (6.04, 11.79), (3.03, 5.12), None),
          "IT2a": ((".65", ".43"), ("a2b1", "a1b1"), (5.76, 11.12), (2.78, 4.42), (.125, .240))}
for reading, (gains, best, z, rz, bits) in pooled.items():
    for i, lang in enumerate("AB"):
        m = R["cells"][f"{reading} pooled/{lang}"]
        half = .5 * 10 ** -(len(gains[i]) - 1)
        add(f"{reading} pooled {lang} gain", float(gains[i]), round(m["item1"]["gain"], 4), half, False)
        add(f"{reading} pooled {lang} best", best[i], f"a{m['item1']['a']}b{m['item1']['b']}", "exact", False)
        add(f"{reading} pooled {lang} z", z[i], round(m["item3"]["z"], 4), .005, False)
        add(f"{reading} pooled {lang} reverse z", rz[i], round(m["item3"]["rz"], 4), .005, False)
        if bits:
            add(f"{reading} pooled {lang} best bits", bits[i], round(m["item1"]["bits"], 4), .0005, False)

# F798 statements not already a report row
cells3 = [f"{r} {h}" for r in ("ZL3b", "IT2a") for h in ("1/A", "2/B", "3/B")]
counts = [positives(k, i) for k in cells3 for i in ("item1", "item3")]
widest = max(count_tol(k) for k in counts)
add("F798 draws positive, lowest of 12", 17, min(counts), widest, True)
add("F798 draws positive, highest of 12", 20, max(counts), widest, True)
for reading in ("ZL3b", "IT2a"):
    key = f"{reading} 2/B"
    gain, low = R["cells"][key]["item1"]["gain"], min(d["item1"]["gain"] for d in R["draws"][key])
    add(f"{key} item1 below every size-matched draw", "yes", "yes" if gain < low else f"no (lowest draw {low:.4f})",
        "exact", True)
cuts = {k.split()[2]: v for k, v in R["loqo"].items() if k.startswith("ZL3b 2/B ")}
add("F798 hand 2 item1 without quire M", .61, round(cuts["M"]["item1"]["gain"], 4), tol("ZL3b 2/B", "gain", .005), True)
add("F798 quire M pages", 20, cuts["M"]["pages"], "exact", True)
others = [v["item1"]["gain"] for q, v in cuts.items() if q != "M"]
add("F798 hand 2 item1 with quire M, min", .08, round(min(others), 4), tol("ZL3b 2/B", "gain", .005), True)
add("F798 hand 2 item1 with quire M, max", .26, round(max(others), 4), tol("ZL3b 2/B", "gain", .005), True)

with open(out, "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow("name T689 recount tolerance deciding pass".split())
    w.writerows(rows)
dec = [r for r in rows if r[4] == "yes"]
print(f"{len(rows)} rows, {sum(r[5] == 'pass' for r in rows)} pass; deciding {len(dec)}, {sum(r[5] == 'pass' for r in dec)} pass")
for r in rows:
    if r[5] != "pass":
        print("FAIL", r)
