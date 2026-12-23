"""T1237: compare the replayed T804 outputs with T804's and check the F906 row. Prints compare.md.

Usage: python3.14 -I -B t1237_compare.py ROOT [REPLAY_DIR]
Exit 0 when the scope arm's numbers all match and F906 follows from them.
"""
import csv
import os
import re
import sys
from collections import Counter

ROOT = sys.argv[1]
REPLAY = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "results/t1237/replay")
OLD = os.path.join(ROOT, "results/t804")
NUM = re.compile(r"\d*\.?\d+(?:,\d{3})*")
bad = []


def read(path):
    with open(path, "rb") as f:
        return f.read()


def table(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def cell(t):
    return t.replace("|", "/")


print("# T1237 · Compared numbers\n")
print("## Files\n")
print("| Arm | File | Bytes T804 | Bytes replay | Identical |")
print("|---|---|---:|---:|---|")
for arm in ("scope", "commit"):
    for name in ("items.csv", "README.md"):
        a, b = read(os.path.join(OLD, name)), read(os.path.join(REPLAY, arm, name))
        print(f"| {arm} | {name} | {len(a)} | {len(b)} | {'yes' if a == b else 'NO'} |")
        if a != b:
            bad.append(f"{arm}/{name} differs")

old, new = table(os.path.join(OLD, "items.csv")), table(os.path.join(REPLAY, "scope", "items.csv"))
if len(old) != len(new):
    bad.append(f"row count {len(old)} against {len(new)}")

a_lines = read(os.path.join(OLD, "README.md")).decode().split("\n")
b_lines = read(os.path.join(REPLAY, "scope", "README.md")).decode().split("\n")
a_nums = [NUM.findall(x) for x in a_lines]
b_nums = [NUM.findall(x) for x in b_lines]
for i in range(max(len(a_nums), len(b_nums))):
    if a_nums[i:i + 1] != b_nums[i:i + 1]:
        bad.append(f"README.md:{i + 1} numbers differ")

rows = new
c1 = Counter(r["cause"] for r in rows)
rd = Counter(r["other_reading"] for r in rows)
mu = Counter(r["more_units"] for r in rows)
pick = lambda col, v: ", ".join(r["finding"] for r in rows if r[col] == v)
by = {r["finding"]: r for r in rows}
ids = [int(r["finding"][1:]) for r in rows]
ledger = {r["id"]: r for r in table(os.path.join(ROOT, "findings.csv"))}
in_range = sum(705 <= int(k[1:]) <= 894 for k in ledger)
f906 = " ".join(ledger["F906"].values())
readme = "\n".join(b_lines)

checks = [
    ("undecided findings", "53", str(len(rows))),
    ("item ids inside F705-F894", "53 of 53", f"{sum(705 <= n <= 894 for n in ids)} of {len(ids)}"),
    ("findings in F705-F894 (README, typed into the script)", "190", str(in_range)),
    ("gate failed", "23", str(c1["GATE"])),
    ("between bars", "15", str(c1["BARS"])),
    ("tests or readings split", "7", str(c1["SPLIT"])),
    ("control failed", "2", str(c1["CONTROL"])),
    ("other", "6", str(c1["OTHER"])),
    ("decidable by another reading: yes", "0", str(rd["Y"])),
    ("decidable by another reading: partly", "6", str(rd["P"])),
    ("decidable by more units: yes", "4", str(mu["Y"])),
    ("decidable by more units: partly", "2", str(mu["P"])),
    ("own-generated-text items that could gain units", "F722, F728, F731, F742", pick("more_units", "Y")),
    ("cheap reruns (class D)", "F728, F731, F742", pick("rerun_class", "D")),
    ("verdicts that differ from the literal rule", "F709, F793, F860",
     ", ".join(x for x in ("F709", "F793", "F860") if x in readme and x in by)),
    ("effect far above a failed gate's plant: cause", "GATE, GATE, GATE",
     ", ".join(by[x]["cause"] for x in ("F838", "F841", "F846"))),
    ("needs more units than the book holds: class", "C, C, C, C",
     ", ".join(by[x]["rerun_class"] for x in ("F788", "F806", "F839", "F869"))),
]
print("\n## F906 row and T804 summary, recomputed from the scope arm\n")
print("| Number | Logged | Replay | Match |")
print("|---|---|---|---|")
for name, want, got in checks:
    print(f"| {name} | {want} | {got} | {'yes' if want == got else 'NO'} |")
    if want != got:
        bad.append(f"{name}: {want} against {got}")
for s in ("23 are undecided because a gate failed", "15 because the score fell between the bars",
          "of 53 undecided findings from F705 to F894", "4 yes, 2 partly", "0 yes, 6 partly"):
    if s not in f906:
        bad.append(f"F906 row lacks '{s}'")
print("\nThe verdicts row is a presence check only: that F709, F793 and F860 differ is the auditor's reading. "
      "Their `rule_output` cells are in the last table.")

print("\n## README numbers, line by line\n")
print("| Line | Numbers in T804 | Numbers in replay | Match |")
print("|---:|---:|---:|---|")
print(f"| all {len(a_lines)} | {sum(map(len, a_nums))} | {sum(map(len, b_nums))} | "
      f"{'yes' if a_nums == b_nums else 'NO'} |")

print("\n## Count tables in the README\n")
print("| T804 row | Replay row | Match |")
print("|---|---|---|")
for a, b in zip(a_lines, b_lines):
    if a.startswith("|") and NUM.search(a) and not a.startswith("| F"):
        print(f"| {a.strip('| ').replace('|', ';')} | {b.strip('| ').replace('|', ';')} | {'yes' if a == b else 'NO'} |")

print("\n## Numbers per item (items.csv)\n")
print("Cells that hold a digit. The finding and task ids are row keys and are not listed.\n")
print("| Finding | Column | T804 | Replay | Match |")
print("|---|---|---|---|---|")
total = 0
for a, b in zip(old, new):
    for col in a:
        if a[col] != b.get(col):
            bad.append(f"items.csv {a['finding']} {col}")
        if col in ("finding", "task", "title") or not NUM.search(a[col] + b.get(col, "")):
            continue
        x, y = NUM.findall(a[col]), NUM.findall(b.get(col, ""))
        total += len(x)
        same = a[col] == b.get(col)
        shown = a[col] if col not in ("refs", "estimate_basis", "deciding_numbers") else " ".join(x)
        other = b[col] if col not in ("refs", "estimate_basis", "deciding_numbers") else " ".join(y)
        print(f"| {a['finding']} | {col} | {cell(shown)} | {cell(other)} | {'yes' if same else 'NO'} |")
print(f"\n{total} numbers in items.csv cells.")

print("\n## rule_output of the three verdicts\n")
print("| Finding | rule_output |")
print("|---|---|")
for x in ("F709", "F793", "F860"):
    print(f"| {x} | {cell(by[x]['rule_output'])} |")

print(f"\nMismatches: {len(bad)}")
for b in bad:
    print(f"- {b}")
sys.exit(1 if bad else 0)
