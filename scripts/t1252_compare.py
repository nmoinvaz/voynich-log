"""T1252: compare the T976 replay with results/t976. Usage: t1252_compare.py OLD NEW"""
import csv, re, sys
from pathlib import Path

import numpy as np

old, new = Path(sys.argv[1]), Path(sys.argv[2])


def rows(path):
    with open(path) as fh: return list(csv.reader(fh))


for name in ("gate_summary.csv", "gate.csv", "verdict.txt"):
    a, b = (old / name).read_bytes(), (new / name).read_bytes()
    print(f"{name}: {'byte-identical' if a == b else 'DIFFERS'} ({len(a)} and {len(b)} bytes)")
for name in ("gate_summary.csv", "gate.csv"):
    a, b = rows(old / name), rows(new / name)
    assert len(a) == len(b) and a[0] == b[0]
    cells = sum(len(r) for r in a[1:])
    diff = [(i + 1, x, y) for i, (x, y) in enumerate(zip(a, b)) if x != y]
    print(f"{name}: {len(a) - 1} rows, {cells} cells, {len(diff)} rows differ")
    for d in diff: print(" ", *d)


def derived(folder, reading):
    r = [x for x in csv.DictReader(open(folder / "gate.csv")) if x["reading"] == reading]
    get = lambda k, t=None: np.array([float(x[k]) for x in r if t in (None, x["truth"])])
    junction = get("N", "junction")
    return {"junction N mean": f"{junction.mean():.4f}", "junction N max": f"{junction.max():.4f}",
            "junction N sd": f"{junction.std(ddof=1):.4f}",
            "class N above own plant median": f"{(get('N', 'classes') - get('plant_median', 'classes')).mean():.4f}",
            "plant max above plant median": f"{(get('plant_max') - get('plant_median')).mean():.4f}"}


for reading in ("ZL3b", "IT2a"):
    a, b = derived(old, reading), derived(new, reading)
    for k in a: print(f"{reading} {k}: {a[k]} {b[k]}")
print(re.search(r"total variation [.\d]+", (new / "gate.log").read_text())[0])
