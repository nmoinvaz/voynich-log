#!/usr/bin/env python3
"""Exploratory: the T639 controls with the plant set to the manuscript's q above ch count.

Usage: python3 -I -B t1511_size.py IVTFF_DIR
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1511_recount as R


class Sized(R.Section):
    def __init__(self, paragraphs):
        super().__init__(paragraphs)
        self.observed = R.anchors(self)[0]

    def plant(self, text, target, rng):
        return super().plant(text, self.observed, rng)

    def cluster(self, text, target, rng, attempts=2000, revert=frozenset()):
        return super().cluster(text, self.observed, rng, attempts, revert)


print("reading section target kind completed R1 R2 both")
for reading in ("ZL3b", "IT2a"):
    data = R.load(f"{sys.argv[1]}/{reading}-n.txt")
    for name in "AB":
        section = Sized(data[name])
        for kind, t in R.cell(section)[2].items():
            print(reading, name, section.observed, kind, t["completed"], t["R1"], t["R2"], t["both"], flush=True)
