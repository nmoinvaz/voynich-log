"""Print every number in T731's table files beside its replayed value."""
from pathlib import Path
import re

res = Path(__file__).resolve().parents[1] / "results"
total = bad = 0
print("| File:line | Row | Logged | Replayed | Match |\n|---|---|---|---|---|")
for name in ("control.md", "tables.md"):
    old, new = ((res / d / name).read_text().splitlines() for d in ("t731", "t1174/replay"))
    if len(old) != len(new):
        raise SystemExit(f"{name}: line count differs")
    for n, (a, b) in enumerate(zip(old, new), 1):
        if not a.startswith("| ") or a.startswith(("| Reading |", "| Sample |", "| ---")):
            continue
        x, y = ([s.strip() for s in line.split("|")[1:-1]] for line in (a, b))
        keys = next((i for i, s in enumerate(x) if re.fullmatch(r"[+-]?[\d.]+|—", s)), len(x) - 1)
        numbers = sum(bool(re.fullmatch(r"[+-]?[\d.]+", s)) for s in x[keys:])
        total += numbers
        bad += x != y
        print(f"| {name}:{n} | {' '.join(x[:keys])} | {', '.join(x[keys:])} | "
              f"{', '.join(y[keys:])} | {'yes' if x == y else 'NO'} |")
print(f"\n{total} numbers compared, {bad} rows differ.")
