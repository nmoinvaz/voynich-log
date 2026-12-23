"""Compare the replayed T851 files with its committed files, README numbers and F938."""
import csv
from hashlib import sha256
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent.parent
OLD, NEW = ROOT / "results/t851", ROOT / "results/t1246/replay"
rows = []


def add(source, what, old, new):
    rows.append((source, what, str(old), str(new), "yes" if str(old) == str(new) else "NO"))


def read(name):
    with (NEW / name).open() as handle:
        return list(csv.DictReader(handle))


def num(text):
    return int(text.replace(",", ""))


def find(pattern, text):
    match = re.search(pattern, text)
    if not match:
        sys.exit("text not found: " + pattern)
    return match.groups()


for path in sorted(OLD.glob("*.csv")):
    add("cmp", path.name + " SHA-256", sha256(path.read_bytes()).hexdigest()[:16],
        sha256((NEW / path.name).read_bytes()).hexdigest()[:16])

readme = (OLD / "README.md").read_text()
flat = " ".join(readme.split())
coverage = {r["status"]: r for r in read("coverage.csv")}
units = ("strata", "tokens", "marks")
labels = {"single_page": "Occurs on a single page",
          "constant": "Multiple pages, all flags equal",
          "mobile": "Multiple pages, both flag values", "total": "Total"}
coverage["total"] = {u: sum(int(r[u]) for r in coverage.values()) for u in units}
for status, label in labels.items():
    old = find(rf"\| {label} \| ([\d,]+) \| ([\d,]+) \| ([\d,]+) \|", readme)
    for unit, value in zip(units, old):
        add("README", f"{status} {unit}", num(value), coverage[status][unit])

trials = read("trials.csv")
gate = read("gate.csv")[0]
for arm, label, column in (("0", "Uniform", "negatives"), ("1", "Favored pages", "plants")):
    calls, total = find(rf"\| {label} \| (\d+)/(\d+) \|", readme)
    mine = [r for r in trials if r["arm"] == arm]
    add("README", f"{label} calls", calls, gate[column])
    add("README", f"{label} calls, from trials", calls, sum(int(r["hit"]) for r in mine))
    add("README", f"{label} trials", total, len(mine))
add("README", "trials with zero pairs", len(trials), sum(int(r["pairs"]) == 0 for r in trials))
add("README", "trials with zero null mean", len(trials),
    sum(float(r["null_mean"]) == 0 for r in trials))
add("README", "trials with p = 1", len(trials), sum(float(r["p"]) == 1 for r in trials))
add("README", "gate status", "untestable", gate["status"])
add("README", "marks that can change pages", 1 if "Only one marked token" in flat else "?",
    coverage["mobile"]["marks"])

source = (ROOT / "scripts/t851_gate.py").read_text()
design = (("page weight", r"eight times", "8", r"weights\[winners\] = (\d+)"),
          ("null draws", r"its (999) null", None, r"groups, (999), rng"),
          ("plant call floor", r"At least (80)", None, r"calls\[1\]>=(\d+)"),
          ("negative call ceiling", r"At most (10) \|", None, r"calls\[0\]<=(\d+)"))
for what, in_readme, value, in_code in design:
    found = find(in_readme, flat)
    add("README", what + " (script constant)", value or found[0], find(in_code, source)[0])

published = (ROOT / "results/t162_169.md").read_text().split("## T167:")[1].split("## ")[0]
expected = re.findall(r"^\| (hand|section) (\S+) \| ([\d,]+) \| ([\d.]+%) \|", published, re.M)
replayed = read("reproduction.csv")
add("T167", "published rows", len(expected), len(replayed))
for (group, value, tokens, rate), row in zip(expected, replayed):
    add("T167", f"{group} {value}", f"{tokens} {rate}", f"{row['tokens']} {row['rate']}")
    add("T167", f"{group} {value} row name", f"{group} {value}", f"{row['group']} {row['value']}")

with (ROOT / "findings.csv").open() as handle:
    finding = next(r for r in csv.DictReader(handle) if r["id"] == "F938")
text = " ".join(finding.values())
for what, pattern, new in (
        ("all marks", r"one of (\d+) marks", coverage["total"]["marks"]),
        ("single-page marks", r"(\d+) sit in", coverage["single_page"]["marks"]),
        ("constant multipage marks", r"and (\d+) in multipage", coverage["constant"]["marks"]),
        ("strata", r"([\d,]+) strata over", coverage["total"]["strata"]),
        ("readable tokens", r"over ([\d,]+) readable", coverage["total"]["tokens"]),
        ("mixed strata", r"(\d+) stratum of", coverage["mobile"]["strata"]),
        ("mixed stratum tokens", r"stratum of (\d+) tokens", coverage["mobile"]["tokens"])):
    add("F938", what, num(find(pattern, text)[0]), new)
add("F938", "movable marks", 1 if "only one of" in text else "?", coverage["mobile"]["marks"])
add("F938", "gate calls, both arms", "0 0" if "zero calls in both arms" in text else "?",
    f"{gate['negatives']} {gate['plants']}")

add("gate.csv", "ZL SHA-256 prefix", "bf5b6d4ac1e3a51b", gate["sha256"][:16])
exits = dict(line.split() for line in (NEW / "logs/exits.txt").read_text().splitlines())
for mode, code in (("gate", 1), ("check", 0), ("verify_gate", 1), ("verify_check", 0),
                   ("mutate", 1)):
    add("exit", mode, code, exits[mode])

table = ["# T1246 compared values", "",
         "| # | Source | Value | T851 | Replay | Match |", "|---:|---|---|---|---|---|"]
table += [f"| {i} | " + " | ".join(row) + " |" for i, row in enumerate(rows, 1)]
(ROOT / "results/t1246/compare.md").write_text("\n".join(table) + "\n")
bad = sum(row[-1] != "yes" for row in rows)
print(len(rows), "compared,", bad, "differ")
sys.exit(1 if bad else 0)
