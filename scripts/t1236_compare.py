"""Compare replayed audit.csv and counts.csv with T803's, and recheck the numbers in its README.

usage: python3 -I -B scripts/t1236_compare.py <original results/t803> <replay dir> ...
"""
import csv
import re
import sys
from pathlib import Path

orig = Path(sys.argv[1])
for rep in map(Path, sys.argv[2:]):
    print("==", rep.name)
    for name in ("audit.csv", "counts.csv"):
        a, b = orig / name, rep / name
        if not b.is_file():
            print(name, "missing from replay")
            continue
        x, y = list(csv.reader(open(a, newline=""))), list(csv.reader(open(b, newline="")))
        cells = sum(len(r) for r in x)
        diff = [(i + 1, x[0][j], p, q) for i, (r, s) in enumerate(zip(x, y))
                for j, (p, q) in enumerate(zip(r, s)) if p != q]
        print(name, "byte-identical" if a.read_bytes() == b.read_bytes() else "DIFFERS",
              f"rows {len(x)}/{len(y)} cells {cells}/{sum(len(r) for r in y)} differing {len(diff)}")
        for d in diff:
            print("  ", d)
    if not (rep / "counts.csv").is_file():
        continue
    audit = {r["finding"]: r for r in csv.DictReader(open(rep / "audit.csv", newline=""))}
    counts = list(csv.DictReader(open(rep / "counts.csv", newline="")))
    readme = (orig / "README.md").read_text().splitlines()
    n = bad = 0
    for line in readme:
        cols = [c.strip() for c in line.split("|")[1:-1]]
        if len(cols) == 3 and cols[1].isdigit():  # counts table
            row = next(c for c in counts if c["class"] == cols[0])
            n += 1
            if (row["count"], row["findings"] or "none") != (cols[1], cols[2]):
                bad += 1
                print("  counts table mismatch", cols, row)
        if len(cols) == 6 and re.fullmatch(r"F\d+", cols[0]):  # per-item table
            r = audit[cols[0]]
            first = re.search(r"[\w./-]+:\d+", r["refs"]).group()
            pairs = [(cols[1], r["task"]), (cols[3], r["plant_size"][:len(cols[3])]),
                     (cols[4], r["detection"][:len(cols[4])]), (cols[5], first)]
            for got, want in pairs:
                n += 1
                if got != want.strip():
                    bad += 1
                    print("  item table mismatch", cols[0], repr(got), repr(want))
    refs = {m for r in audit.values() for m in re.findall(r"results/[\w./-]+:\d+", r["refs"])}
    cited = [m for line in readme if not line.startswith("| F") for m in re.findall(r"results/[\w./-]+:\d+", line)]
    print(f"README table fields {n}, mismatches {bad}")
    print("README prose citations", len(cited), "not among audit.csv refs:", [c for c in cited if c not in refs])
