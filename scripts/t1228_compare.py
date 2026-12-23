"""Compares every output in results/t773 with its replay, by bytes and then by number. Prints a markdown table."""
import filecmp
import json
import re
from pathlib import Path

root = Path(__file__).resolve().parents[1]
old, new = root / "results/t773", root / "results/t1228/replay"


def leaves(x):
    if isinstance(x, dict):
        return sum((leaves(v) for v in x.values()), [])
    if isinstance(x, list):
        return sum((leaves(v) for v in x), [])
    return [x]


total = same = nums = 0
print("| File | Bytes | Values compared | Differ |\n|---|---|---:|---:|")
for f in sorted(old.rglob("*")):
    rel = f.relative_to(old)
    if not f.is_file() or f.name.startswith("done.") or rel.name in ("plan.md", "README.md"):
        continue
    g = new / rel
    total += 1
    if not g.exists():
        print(f"| {rel} | missing | - | - |")
        continue
    eq = filecmp.cmp(f, g, shallow=False)
    same += eq
    if f.suffix == ".json":
        a, b = leaves(json.loads(f.read_text())), leaves(json.loads(g.read_text()))
    else:
        a, b = (re.findall(r"[-+]?\d+(?:\.\d+)?", p.read_text()) for p in (f, g))
    nums += len(a)
    bad = sum(x != y for x, y in zip(a, b)) + abs(len(a) - len(b))
    print(f"| {rel} | {'identical' if eq else 'differs'} | {len(a)} | {bad} |")
print(f"\n{same} of {total} files identical; {nums} values compared.")
