"""Copy findings.csv up to and including one finding id, line for line.

usage: python3 -I -B scripts/t1236_cut.py <findings.csv> <last id> <out>
"""
import sys

src, last, out = sys.argv[1:]
lines = open(src, "rb").read().splitlines(keepends=True)
k = next(i for i, line in enumerate(lines) if line.startswith(last.encode() + b","))
with open(out, "xb") as fh:
    fh.write(b"".join(lines[: k + 1]))
