#!/usr/bin/env python3
"""Run after the counts are committed: parsed data and report citations against T1282's own."""
import csv
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t1282_lib as T  # noqa: E402
import t1567_count as C  # noqa: E402

RUN = HERE.parent / "results/t1282/run1"


def plain(units):
    return [[(round(h, 12), list(w)) for h, w in lines] for lines in units]


for name in ("ZL3b-n.txt", "IT2a-n.txt"):
    path = os.path.join(C.DL, "ivtff", name)
    mine, theirs = C.load_ivtff(name), T.ivtff(path)
    a = [p["lines"] for p in mine.values()]
    b = [p["lines"] for p in theirs]
    print(name, "pages", len(a), len(b), "parsed lines equal", a == b)
    herbal = C.ivtff_sets(mine)[0]
    print(name, "herbal units equal", plain(herbal) == plain(u for _, u in T.voynich_sets(path)[0]),
          "units with no kept word", sum(not any(w for _, w in lines) for lines in herbal))
print("macer units equal", plain(C.macer()[1]) == plain(u for _, u in T.macer(C.VERS)))
mine, theirs = plain(C.dioscorides()[1]), plain(u for _, u in T.dioscorides(C.DIOSC))
print("dioscorides units", len(mine), len(theirs), "equal", mine == theirs)


def table(name):
    with open(RUN / name, encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


for reading in ("ZL3b", "IT2a"):
    rows = table(f"controls_plant_{reading}.csv")
    for key in ("types", "p_bh", "hits", "plant_pages", "found"):
        values = [float(r[key]) for r in rows]
        print(reading, key, "rows", len(rows), "min", min(values), "max", max(values))
for name in ("macer", "dioscorides"):
    rows = table(f"controls_{name}.csv")
    floor = [(line, r["word"], r["variance"]) for line, r in enumerate(rows, 2) if r["hits"] == "0"]
    print(name, "types", len(rows), "min p_bh", min(float(r["p_bh"]) for r in rows), "floor", floor)
for line, text in enumerate((RUN / "exit_codes.txt").read_text().splitlines(), 1):
    print("exit_codes", line, text)
print((RUN / "checks.txt").read_text(), end="")
files = sorted(os.listdir(RUN))
same = all((RUN / f).read_bytes() == (RUN.parent / "run2" / f).read_bytes() for f in files)
print("T1282 run1 and run2", len(files), "files identical", same)
