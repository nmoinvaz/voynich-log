"""Compare every number in T667's README and findings row F758 with the replayed tables."""
from pathlib import Path
import csv
import sys

ROOT = Path(__file__).resolve().parents[1]
NEW = (ROOT / "results/t993/t667/tables.md").read_text()
OLD = (ROOT / "results/t667/README.md").read_text()


def rows(text, head):
    block = text.split(head, 1)[1].split("\n## ")[0]
    out = [[c.strip() for c in s.split("|")[1:-1]] for s in block.splitlines() if s.startswith("|")]
    return out[2:]


def number(s):
    return float(s.replace("−", "-").split("/")[0].replace(",", ""))


bad = []
table = ["| Source | Item | Logged | Replayed | Match |", "|---|---|---:|---:|---|"]


def check(source, item, logged, replayed, ok):
    table.append(f"| {source} | {item} | {logged} | {replayed} | {'yes' if ok else 'NO'} |")
    if not ok:
        bad.append(item)


main = {r[0]: r for r in rows(NEW, "## Main comparisons")}
obs = {(r[0], r[1]): r for r in rows(NEW, "## Observed contrasts")}
old_main = rows(OLD, "## Continuing lines")
assert len(old_main) == 27 == len(main)
for r in old_main:
    new = main[r[0]]
    for i, name in enumerate("Text Pages Lines Mean Low High Null-SD Mean/null-SD".split()):
        if i:
            check("README main", f"{r[0]} {name}", r[i], new[i], r[i] == new[i])

second = rows(OLD, "## Secondary comparisons")
assert len(second) == 6
for r in second:
    reading, lg = r[0].split()
    key = {"ZL": "ZL3b", "IT": "IT2a", "GC": "GC2a"}[reading] + "-" + lg
    for value, sample in zip(r[1:], ("Main", "No-m", "Final", "First")):
        new = obs[key, sample][3]
        check("README secondary", f"{key} {sample}", value, new, abs(number(value) - number(new)) < 1e-9)

stand = NEW.split("## Standardized shuffles")[1].split("## Main")[0]
tail = next(s for s in stand.splitlines() if " draws. Mean " in s).replace(",", "").rstrip(".").split()
plants = rows(NEW, "## Rerun shortening plants")
control = rows(OLD, "## Controls and reproduction")
for r, new in zip(control[:3], (tail[3], tail[5], tail[-1])):
    check("README control", r[0], r[1], new, abs(number(r[1]) - number(new)) < 1e-9)
found = sorted({f"{p[-1]} / {p[2]}" for p in plants})
check("README control", "plants in nine texts", control[3][1], f"{', '.join(found)} in {len(plants)}",
      found == ["20 / 20"] and len(plants) == 9)
check("README control", "standardized shuffles", "5,400", tail[0], tail[0] == "5400")

# findings row F758
row = next(r for r in csv.DictReader((ROOT / "findings.csv").open()) if r["id"] == "F758")
text = " ".join(row[k] for k in ("finding", "key_numbers", "controls"))


def three(x):
    return f"{float(x):+.3f}".replace("+0.", "+.").replace("-0.", "-.")


def two(x):
    return f"{float(x):+.2f}".replace("+0.", "+.").replace("-0.", "-.")


zb = main["ZL3b-B"]
panel = {k: float(v[3]) for k, v in main.items() if "-" not in k}
others = sorted(v for k, v in panel.items() if k != "D4")
d4 = main["D4"]
items = [
    ("ZL B D", "-.245", three(zb[3])), ("IT2a B D", "-.352", three(main["IT2a-B"][3])),
    ("GC2a B D", "-.268", three(main["GC2a-B"][3])), ("ZL A D", "+.011", three(main["ZL3b-A"][3])),
    ("20 of 21 low", "+.02", two(others[0])), ("20 of 21 high", "+.37", two(others[-1])),
    ("lowest manuscript", "D4", min(panel, key=panel.get)), ("D4 D", "-.135", three(d4[3])),
    ("ZL B lines", "1,432", f"{int(zb[2]):,}"), ("ZL B low", "-.302", three(zb[4])),
    ("ZL B high", "-.188", three(zb[5])), ("D4 low", "-.216", three(d4[4])), ("D4 high", "-.053", three(d4[5])),
    ("ZL B null SD", ".027", three(zb[6]).lstrip("+")), ("ZL B z", "-9.1", f"{float(zb[7]):.1f}"),
    ("ZL B first word", "+.15", two(obs["ZL3b-B", "First"][3])),
    ("ZL B paragraph-final", "+.27", two(obs["ZL3b-B", "Final"][3])),
]
for item, logged, new in items:
    check("F758", item, logged, new, logged == new and (item == "lowest manuscript" or logged in text))
inside = sum(.06 <= round(v, 2) <= .34 for v in panel.values())
check("F758", "manuscript means mostly +.06 to +.34", "mostly", f"{inside} of 21", inside > 10)

a = float(main["ZL3b-A"][3])
check("rule", "ZL A inside manuscript range", "yes", "yes" if min(panel.values()) <= a <= max(panel.values()) else "no",
      min(panel.values()) <= a <= max(panel.values()))
check("rule", "ZL B below all manuscripts", "yes", "yes" if float(zb[3]) < min(panel.values()) else "no",
      float(zb[3]) < min(panel.values()))
check("rule", "ZL B interval overlaps D4", "yes", "yes" if float(zb[5]) >= float(d4[3]) or float(zb[5]) >= float(d4[4]) else "no",
      float(zb[5]) >= float(d4[4]))
word = NEW.strip().splitlines()[-1].rstrip(".")
check("rule", "verdict word", "Between", word, word == "Between")

(ROOT / "results/t993/t667/compare.md").write_text("\n".join(table) + "\n")
print(f"{len(table) - 2} compared, {len(bad)} differ: {bad}")
sys.exit(bool(bad))
