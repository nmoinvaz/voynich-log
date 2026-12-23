"""Compares the T787 replay with results/t787 and F879. Run from the repo root; exit 1 on a decisive difference."""
import csv, filecmp, hashlib, json, sys
from pathlib import Path

OLD, NEW = Path("results/t787"), Path("results/t1185/replay")
bad = 0

print("| File | Result |\n|---|---|")
for f in sorted(p.relative_to(OLD) for p in OLD.rglob("*") if p.is_file()):
    if str(f).startswith("plan."): continue  # copied inputs
    if filecmp.cmp(OLD / f, NEW / f, shallow=False): r = "identical"
    else:
        a, b = (OLD / f).read_text().splitlines(), (NEW / f).read_text().splitlines()
        d = [(i + 1, x, y) for i, (x, y) in enumerate(zip(a, b)) if x != y]
        host = f.name == "t787.svg" and len(a) == len(b) and len(d) == 1 and "CPU" in d[0][1] and "macOS" in d[0][2]
        r = f"differs only in the machine line (line {d[0][0]})" if host else "DIFFERS"
        bad += not host
    print(f"| `{f}` | {r} |")

row = next(r for r in csv.reader(open("findings.csv")) if r[0] == "F879")
text = " ".join(row)
sc = json.loads((NEW / "score.json").read_text())["cells"]
cn = json.loads((NEW / "counts.json").read_text())
p, A, B = sc["pooled"], sc["A"], sc["B"]
gates = [json.loads(f.read_text())["detected"] for f in NEW.glob("gate_*.json")]
pct = 100 * (p["S"] - p["base1"]["null_mean"]) / p["base1"]["null_mean"]
# quantity, as written in F879, replay value formatted the same way
checks = [
    ("pooled S", "792", f"{p['S']}"),
    ("pooled base 1 bar", "811.9", f"{p['base1']['bar']:.1f}"),
    ("pooled base 1 mean", "858.9", f"{p['base1']['null_mean']:.1f}"),
    ("pooled S against base 1 mean", "-7.8%", f"{pct:+.1f}%"),
    ("sheets", "26 sheets", f"{p['sheets']} sheets"),
    ("pooled base 2 bar", "1,299", f"{p['base2']['bar']:,.0f}"),
    ("pooled base 2 mean", "1,443", f"{p['base2']['null_mean']:,.0f}"),
    ("A S", "A 477", f"A {A['S']}"),
    ("A base 1 bar", "494.6", f"{A['base1']['bar']:.1f}"),
    ("B S", "B 315", f"B {B['S']}"),
    ("B base 1 bar", "295.8", f"{B['base1']['bar']:.1f}"),
    ("cross-leaf S", "530", f"{p['S_cross']}"),
    ("cross-leaf base 1 bar", "543.2", f"{p['base1']['bar_cross']:.1f}"),
    ("same-leaf S", "262", f"{p['S_leaf']}"),
    ("same-leaf base 1 bar", "249.8", f"{p['base1']['bar_leaf']:.1f}"),
    ("gates passing at 20", "every gate 20 of 20", f"every gate {min(gates)} of 20" if len(gates) == 6 else f"{len(gates)} gates"),
    ("sheets alone under base 1", "9 of 26", f"{cn['pooled']['base1_sheets_alone']} of {cn['pooled']['sheets']}"),
]
print("\n| F879 quantity | F879 | Replay | Result |\n|---|---|---|---|")
for q, old, new in checks:
    assert old in text, f"{old!r} is not in F879"
    ok = old == new
    bad += not ok
    print(f"| {q} | {old} | {new} | {'same' if ok else 'DIFFERS'} |")
assert p["base1"]["below"] and p["base2"]["below"] and A["base1"]["below"] and not B["base1"]["below"]
assert p["base1"]["cross_below"] and not p["base1"]["leaf_below"]

with open(NEW / "texts.sha256", "w") as out:
    for f in sorted(p for p in NEW.rglob("*") if p.is_file() and p.name != "texts.sha256"):
        out.write(f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {f.relative_to(NEW)}\n")
print(f"\ndecisive differences: {bad}")
sys.exit(bad > 0)
