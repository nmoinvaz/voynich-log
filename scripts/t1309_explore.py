"""Exploratory, run after the deciding pass: how close is each glyph p to the bar."""
import importlib.util
import math
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("final", os.path.join(HERE, "t1309_final.py"))
final = importlib.util.module_from_spec(spec)
spec.loader.exec_module(final)

N = 1000000
for name, f in final.blind.EDITIONS:
    rs = final.runs(os.path.join(final.blind.DATA, f), "Lz")
    res = final.blind.test(final.series(rs, "glyphs"), 999, N)
    p = res["p"]
    print(f"{name}\tdraws\t{N}\tp\t{p:.6f}\tse\t{(p * (1 - p) / N) ** 0.5:.6f}\tbar\t{0.05 / 3:.6f}")


def no_tolerance():
    """The deciding IT2a draws (seed 12), counting ties with and without the 1e-12 slack."""
    rs = final.runs(os.path.join(final.blind.DATA, "IT2a-n.txt"), "Lz")
    prep = [final.blind.prepare(v) for v in final.series(rs, "glyphs")]
    observed = math.fsum(abs(sum(a * b for a, b in zip(x, y))) for x, y in prep)
    rng = random.Random(12)
    slack = strict = 0
    for _ in range(10000):
        totals = []
        for x, y in prep:
            rng.shuffle(y)
            totals.append(abs(sum(a * b for a, b in zip(x, y))))
        total = math.fsum(totals)
        slack += total >= observed - 1e-12 * len(prep)
        strict += total >= observed
    print(f"IT2a ties\tslack {(1 + slack) / 10001:.6f}\tstrict {(1 + strict) / 10001:.6f}")


no_tolerance()
