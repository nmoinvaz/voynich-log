"""T1117: compare every number in T705's JSON files with the replay; check the F788 figures. Usage: t1117_compare.py ROOT"""
import csv
import json
import sys
from pathlib import Path

root = Path(sys.argv[1])
old, new = root / "results/t705", root / "results/t1117/replay"
rows, bad = [], 0


def walk(a, b, path):
    global bad
    if isinstance(a, dict):
        for k in a:
            walk(a[k], b[k], f"{path}.{k}")
    elif isinstance(a, list):
        for i, (x, y) in enumerate(zip(a, b)):
            walk(x, y, f"{path}[{i}]")
        if len(a) != len(b):
            bad += 1
            rows.append((path, "length", len(a), len(b), "DIFF"))
    else:
        ok = a == b
        bad += not ok
        rows.append((path, "value", a, b, "same" if ok else "DIFF"))


for f in sorted(old.glob("*.json")):
    walk(json.loads(f.read_text()), json.loads((new / f.name).read_text()), f.name)
with open(root / "results/t1117/compare.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["path", "kind", "t705", "replay", "result"])
    w.writerows(rows)
print(f"{len(rows)} values compared, {bad} differ")

f788 = []
for r in csv.reader(open(root / "findings.csv")):
    if r and r[0] == "F788":
        f788 = r
text = f788[4]
z, i = (json.loads((new / f"score_{n}.json").read_text()) for n in ("ZL3b", "IT2a"))
g = {n: json.loads((new / f"gate_{n}.json").read_text()) for n in ("ZL3b", "IT2a")}
r2 = lambda x: f"{x:.2f}"
sp = lambda x, d: f"{x:.{d}f}".lstrip("0")
checks = [
    ("ZL breaks", "516", z["break_all"]["n"]), ("ZL O", "23", z["break_all"]["total"]), ("ZL E", "19.1", f"{z['break_all']['exp_total']:.1f}"),
    ("ZL O/E", "1.20", r2(z["break_all"]["total"] / z["break_all"]["exp_total"])), ("ZL p", ".16", sp(z['break_all']['p'], 2)),
    ("IT2a O", "27", i["break_all"]["total"]), ("IT2a E", "19.9", f"{i['break_all']['exp_total']:.1f}"),
    ("IT2a O/E", "1.36", r2(i["break_all"]["total"] / i["break_all"]["exp_total"])), ("IT2a p", ".034", sp(i['break_all']['p'], 3)),
    ("ZL inside O/E", "2.23", r2(z["inside_all"]["total"] / z["inside_all"]["exp_total"])), ("IT2a inside O/E", "2.60", r2(i["inside_all"]["total"] / i["inside_all"]["exp_total"])),
    ("ZL B O/E", "1.25", r2(z["break_B"]["total"] / z["break_B"]["exp_total"])), ("IT2a B O/E", "1.41", r2(i["break_B"]["total"] / i["break_B"]["exp_total"])),
    ("ZL A O/E", "1.09", r2(z["break_A"]["total"] / z["break_A"]["exp_total"])), ("IT2a A O/E", "1.23", r2(i["break_A"]["total"] / i["break_A"]["exp_total"])),
    ("ZL inside p", ".0001", sp(z['inside_all']['p'], 4)), ("IT2a inside p", ".0001", sp(i['inside_all']['p'], 4)),
    ("ZL gate detected", "20", g["ZL3b"]["detected"]), ("IT2a gate detected", "20", g["IT2a"]["detected"]),
    ("ZL cut", "26", g["ZL3b"]["cut"]), ("IT2a cut", "27", g["IT2a"]["cut"]), ("ZL verdict", "undecided", z["verdict"]), ("IT2a verdict", "crosses", i["verdict"]),
    ("cut over E, ZL", "+36%", f"+{(g['ZL3b']['cut'] / g['ZL3b']['expected'] - 1) * 100:.0f}%"),
    ("planted ratio, ZL", "+37%", f"+{(g['ZL3b']['ratio'] - 1) * 100:.0f}%"),
]
per = [c for s in (z, i) for k in ("break_all", "break_A", "break_B") for c in s[k]["counts"]]
lo, hi = min(per), max(per)
checks.append(("per-pair break counts range", "0-7", f"{lo}-{hi}"))
out, miss = ["| Figure | F788 or T705 | Replay | Match |", "|---|---|---|---|"], 0
for name, want, got in checks:
    ok = str(want) == str(got)
    miss += not ok
    out.append(f"| {name} | {want} | {got} | {'yes' if ok else 'NO'} |")
(root / "results/t1117/f788.md").write_text("\n".join(out) + "\n")
print("\n".join(out))
print(f"{miss} F788 figures differ")
print("F788 row found:", bool(text))
