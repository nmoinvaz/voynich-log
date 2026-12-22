"""Check observed reductions and page draws against archived T841 paragraph sums."""
import csv
from fractions import Fraction
from pathlib import Path
from collections import defaultdict

import numpy as np

ROOT = Path(__file__).resolve().parents[1] / "results"


def read(path):
    with (ROOT / path).open() as f:
        return list(csv.DictReader(f))


def verify():
    totals = defaultdict(lambda: defaultdict(lambda: [0, Fraction(), 0]))
    parts = read("t841/paragraphs.csv")
    groups = read("t846/inventory.csv")
    for r, g in zip(parts, groups, strict=True):
        assert all(r[k] == g[k] for k in ("reading", "page", "first", "last"))
        for label in ([g["group"], g["type"]] if g["group"] == "clear" else [g["group"]]):
            row = totals[r["reading"], label][r["page"]]
            row[0] += int(r["sum"])
            row[1] += Fraction(r["expected_sum"])
            row[2] += int(g["interiors"]) - 1
    boot = read("t849/bootstrap.csv")
    for i, row in enumerate(read("t849/score.csv")):
        name, group = row["reading"], row["group"]
        pages = totals[name, group]
        a, b, n = map(sum, zip(*pages.values()))
        assert (a, n) == (int(row["sum"]), int(row["edges"]))
        assert abs(float(1-a/b) - float(row["R"])) < 5.1e-8
        if group in ("clear", "drawing"):
            rng = np.random.default_rng([849, i//4, i%4, 2, 0, 2])
            samples = rng.integers(len(pages), size=(2000, len(pages)))
            weights = np.array([np.bincount(s, minlength=len(pages)) for s in samples])
            arrays = np.array([pages[p][:2] for p in sorted(pages)], dtype=float)
            observed, expected = (weights @ arrays).T
            recorded = [float(x[group]) for x in boot if x["reading"] == name]
            assert np.max(np.abs(1-observed/expected-recorded)) < 5.1e-11
        print(name, group, "pass")


if __name__ == "__main__":
    verify()
