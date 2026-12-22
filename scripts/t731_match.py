"""Compare marked and unmarked paragraph ends on the same pages."""
import argparse
from collections import defaultdict
from contextlib import redirect_stdout
from dataclasses import dataclass
from io import StringIO
from math import isclose
from pathlib import Path
from random import Random
from statistics import fmean
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t727_joins as prev
from t727_joins import ROOT, check, row, table

OUT = ROOT / "t731"
GROUPS = ("All", "Adjacent", "Elsewhere")


@dataclass(frozen=True)
class Line:
    key: tuple
    count: int
    value: float
    group: str

    @property
    def page(self):
        return self.key[0]


def adjacent(seps):
    return len(seps) > 1 and seps[-1] == ","


def match(marked, controls):
    pages = defaultdict(lambda: defaultdict(list))
    for other in controls:
        pages[other.page][other.count].append(other)
    pairs = []
    for line in marked:
        pool = pages[line.page]
        if pool:
            distance = min(abs(line.count-n) for n in pool)
            donors = [r for n, values in pool.items() if abs(line.count-n) == distance for r in values]
            pairs.append((line, distance, donors))
    return pairs


def estimate(pairs):
    if not pairs:
        return None
    groups = defaultdict(list)
    for line, distance, donors in pairs:
        control = fmean(other.value for other in donors)
        groups[line.page].append((line.value, control, line.value-control))
    n = len(groups)
    totals = np.array([np.sum(v, axis=0) for v in groups.values()])
    counts = np.array([len(v) for v in groups.values()])
    rng = Random(731)
    take = np.array([rng.choices(range(n), k=n) for _ in range(2000)])
    means = totals[take, 2].sum(axis=1)/counts[take].sum(axis=1)
    a, b, delta = totals.sum(axis=0)/counts.sum()
    check(isclose(a-b, delta, abs_tol=1e-12), "subtraction")
    return a, b, delta, *np.percentile(means, [2.5, 97.5])


def call(overall, near, other):
    if overall is None:
        return "untestable"
    if overall[-2] <= 0 <= overall[-1]:
        return "line-length artifact"
    if near is not None and other is not None and near[-2] > 0 and other[-2] <= 0 <= other[-1]:
        return "target-linked"
    return "mixed"


def fixture(fault):
    prev.fixture(None)
    check(adjacent(("", ".", "." if fault == "comma" else ",")) and
          not adjacent(("", ",", ".")) and not adjacent((",",)), "last gap")
    marked = [Line(("p", 1), 5, 6, "Adjacent"), Line(("p", 2), 6, 7, "Elsewhere"),
              Line(("q", 1), 5, 1, "Adjacent"), Line(("r", 1), 5, 2, "Adjacent")]
    a, b, c, d = [Line((p, j), n, v, "Plain") for j, (p, n, v) in
                  enumerate([("p", 5, 2), ("p", 5, 4), ("p", 7, 6), ("q", 5, 1)], 4)]
    pairs = match(marked, [a, b, c, d])
    if fault == "tie":
        pairs[1][2].pop()
    check(pairs == [(marked[0], 0, [a, b]), (marked[1], 1, [a, b, c]), (marked[2], 0, [d])],
          "ties and page selection")
    check(np.allclose(estimate(pairs), [14/3, 8/3, 2, 0, 3]), "page weighting")
    check(estimate(pairs[:2])[-3:] == (3, 3, 3) and estimate(pairs[-1:])[-3:] == (0, 0, 0), "plant")
    positive, zero, negative = (.1, .2), (-.2, -.1 if fault == "edge" else 0), (-.3, -.1)
    check([call(*case) for case in [(zero, positive, zero), (positive, positive, zero),
                                     (negative, None, zero), (None, None, None)]]
          == ["line-length artifact", "target-linked", "mixed", "untestable"], "decision precedence")


def control(repo, dl, fault):
    prev.reproduce(repo, dl, None)
    data = prev.inventory(repo, dl)
    with redirect_stdout(StringIO()) as log:
        prev.report(*data)
    check(log.getvalue().encode() == (ROOT / "t727/tables.md").read_bytes()+(
          b"!" if fault == "prior" else b""), "T727 mismatch")
    print("# T731 · Controls")
    print("\nT723 and T727 tables reproduced. T667 samples and original intervals matched.")
    table("Synthetic contrasts", "Sample Expected Recovered")
    for label, target in [("Shift", 3), ("Equal", 0)]:
        a = Line(("p", 1), 7, 2+target, "Adjacent")
        b = Line(("p", 2), 7, 2, "Plain")
        result = estimate(match([a], [b]))
        check(result[-3:] == (target,)*3, "constant shift")
        row(label, target, f"{result[2]:g}")
    return data


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("fixture", "control", "score"))
    parser.add_argument("--mutate", choices=("tie", "edge", "comma", "prior"))
    args = parser.parse_args(sys.argv[5:])
    fixture(args.mutate)
    if args.mode != "fixture":
        repo, dl = Path(sys.argv[1]), Path(sys.argv[4])
        with redirect_stdout(StringIO()) as buffer:
            data = control(repo, dl, args.mutate)
        if args.mode == "control":
            print(buffer.getvalue(), end="")
        else:
            check(buffer.getvalue().encode() == (OUT / "control.md").read_bytes(), "control changed")
            report(repo, dl, *data)
