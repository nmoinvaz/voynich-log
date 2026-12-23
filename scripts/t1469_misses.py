#!/usr/bin/env python3
"""Spread of the two cells that miss their tolerance. Usage: t1469_misses.py DL RESEARCH"""
import math
import random
import sys
from pathlib import Path

source = (Path(__file__).parent / "t1469_reviewed.py").read_text(encoding="utf-8")
R = {}
exec(compile(source.replace("\nmain()\n", "\n"), "t1469_reviewed.py", "exec"), R)
dl, research = sys.argv[1], sys.argv[2]

zl_b = [x for x in R["zl_lines"](f"{dl}/ivtff/ZL3b-n.txt") if x[0] == "B"]
italian = R["tokens"](R["pour"](zl_b, iter(R["bible"]("Italian"))), R["split_natural"])
got = sorted(R["measure"](italian, random.Random(1469500 + s), ks=(5,))["Q5"] for s in range(30))
print(f"Italian B Q5, 30 seeds: min {got[0]:.4f} median {got[15]:.4f} max {got[-1]:.4f}, "
      f"at or above .655: {sum(v >= .655 for v in got)}")

words = [R["UNIT"].findall(w) for w in open(
    f"{research}/voynich_20261028/controls/generated/naibbe_ciphertext.txt",
    encoding="utf-8").read().split() if w.isalpha()]
toks = R["tokens"](R["pseudo"](words), R["split_voynich"])
bodies, closers, pages = ([t[i] for t in toks] for i in (1, 2, 0))
prev = [t[4] for t in toks]
seen = R["cmi"](closers, prev, bodies)
rng = random.Random(1469600)
strata = list(zip(bodies, pages))
null = [R["cmi"](R["shuffled"](closers, strata, rng), prev, bodies) for _ in range(4000)]


def z_of(draws):
    mean = sum(draws) / len(draws)
    sd = math.sqrt(sum((v - mean) ** 2 for v in draws) / len(draws))
    return (seen - mean) / sd


z40 = sorted(z_of(null[i:i + 40]) for i in range(0, 4000, 40))
print(f"Naibbe previous-glyph z: 4000 draws {z_of(null):.2f}; 100 sets of 40 draws: "
      f"min {z40[0]:.2f} median {z40[50]:.2f} max {z40[-1]:.2f}, at or above 9.95: "
      f"{sum(v >= 9.95 for v in z40)}")
