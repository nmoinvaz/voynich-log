"""Compare the replayed T743 tree with results/t743 and with findings row F847.

Usage: python3 -I -B t1216_compare.py TREE
"""
import csv
import filecmp
import json
import sys
from pathlib import Path

W = Path(__file__).resolve().parents[1]
OLD, NEW = W / "results/t743", Path(sys.argv[1]) / "results/t743"

print("== files")
for path in sorted(OLD.iterdir()):
    if path.name == "exits.txt":
        continue
    other = NEW / path.name
    print(path.name, "missing" if not other.exists() else "identical" if filecmp.cmp(path, other, shallow=False) else "DIFFERS")
old = sorted(tuple(x.split()[:3]) for x in (OLD / "exits.txt").read_text().splitlines())
new = sorted(tuple(x.split()[:3]) for p in NEW.glob("done.*.txt") for x in p.read_text().splitlines())
print("exits.txt", "same phases and codes (clock times differ)" if old == new else f"DIFFERS {old} {new}")
print("only in replay:", sorted(p.name for p in NEW.iterdir() if not (OLD / p.name).exists()))
a, b = W / "results/t739/regate.json", NEW / "regate/regate.json"
print("regate/regate.json against results/t739/regate.json:", "identical" if filecmp.cmp(a, b, shallow=False) else "DIFFERS")

calls = json.loads((NEW / "calls.json").read_text())
by = {u["id"]: u for u in calls}
pct = lambda uid: by[uid]["run"]["detected"] / 2
null = [u for u in calls if u["side"] == "null"]
weak = [u for u in null if not u["kept"]]
hand1 = lambda r: [u for u in calls if u["finding"] == "F800" and u["reading"] == r and u["unit"].startswith("1|")]
rows = [
    ("units", 104, len(calls)),
    ("logged excess, stand", 65, sum(u["side"] == "excess" for u in calls)),
    ("logged null", 18, len(null)),
    ("null keeping 80%", 6, len(null) - len(weak)),
    ("null weak", 12, len(weak)),
    ("not read, weak", 21, sum(u["side"] == "not read" and not u["kept"] for u in calls)),
    ("weak null by finding", {"F788": 1, "F800": 3, "F821": 2, "F825": 2, "F840": 4},
     {f: sum(u["finding"] == f for u in weak) for f in sorted({u["finding"] for u in weak})}),
    ("F788 ZL3b cross-break %", 53.5, pct("t705 ZL3b cross-break")),
    ("F800 quire F ZL3b %", 46.5, pct("t712 ZL3b 1|F")),
    ("F800 quire F IT2a %", 35.5, pct("t712 IT2a 1|F")),
    ("F800 quire A IT2a %", 79.5, pct("t712 IT2a 1|A")),
    ("hand 1 quires at 80%, ZL3b", ["1|C"], [u["unit"] for u in hand1("ZL3b") if u["kept"]]),
    ("hand 1 quires at 80%, IT2a", ["1|C"], [u["unit"] for u in hand1("IT2a") if u["kept"]]),
    ("quires at 80% of all F800, ZL3b and IT2a (F847 wording)", "C only",
     [f"{u['reading']} {u['unit']}" for u in calls if u["finding"] == "F800" and u["kept"]]),
    ("hand 1 quires predicted 80%, per reading", [2, 2],
     [sum(u["run"]["predicted"] >= .8 for u in hand1(r)) for r in ("ZL3b", "IT2a")]),
    ("F821 under line ZL3b %", 21, pct("t726 ZL3b label under line")),
    ("F821 under line IT2a %", 22.5, pct("t726 IT2a label under line")),
    ("F825 ZL3b %", 64, pct("t737 ZL3b ring pairs")),
    ("F825 IT2a %", 62, pct("t737 IT2a ring pairs")),
    ("F814 IT2a line n, of 200", 160, by["t724 IT2a (ii) line n opener"]["run"]["detected"]),
    ("completed: F821 ZL3b, IT2a; F840 ZL3b line n", [66, 67, 17],
     [by[k]["run"]["completed"] for k in ("t726 ZL3b label under line", "t726 IT2a label under line", "t730 ZL3b (ii) line n opener")]),
    ("predicted %: same three", [92, 89, 83], [round(100 * by[k]["run"]["predicted"])
     for k in ("t726 ZL3b label under line", "t726 IT2a label under line", "t730 ZL3b (ii) line n opener")]),
    ("standard error near 80%, points", 3, round(100 * (.8 * .2 / 200) ** .5)),
]
print("== numbers (logged, replayed, match)")
for name, logged, got in rows:
    print(f"| {name} | {logged} | {got} | {'yes' if logged == got else 'see note' if isinstance(logged, str) else 'NO'} |")
with open(W / "findings.csv", newline="") as f:
    print("== F847\n" + " / ".join(next(r for r in csv.DictReader(f) if r["id"] == "F847").values()))
