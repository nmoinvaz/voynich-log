"""Outside the rule: T951's z with targets no longer required to differ in first and last unit.
Usage: t951_explore.py DL OUTDIR"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t951_run as T

dl, out = sys.argv[1], Path(sys.argv[2])
rows = []


def add(row, reading, text, lines):
    m = T.measure(lines, f"explore:{row}:{reading}:{text}", strict=False)
    rows.append({"row": row, "reading": reading, "text": text, **m})


lengths = [len(l) for l in T.voynich(dl, "ZL3b", "B")]
for lang, i, ws in T.natural(dl, sum(lengths)): add("natural", "-", f"{lang}{i}", T.lay(ws, lengths))
for reading in T.READINGS:
    lines = T.voynich(dl, reading, "B")
    add("manuscript", reading, "B", lines)
    for kind in ("junction", "classes"):
        for i in range(T.NSEED): add(kind, reading, str(i), T.plant(kind, lines, f"{kind}:{reading}:{i}"))
T.write(out / "explore.csv", rows)
