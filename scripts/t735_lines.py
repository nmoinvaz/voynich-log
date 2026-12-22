"""Measure repeated doubtful gaps, line position and agreement by page."""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations
from math import comb, inf, isclose, isnan, sqrt
from pathlib import Path
from random import Random
from statistics import fmean
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t711_gaps as groups
import t727_joins as joins
from t727_joins import iv, row, table, check

N = 10000
POSITIONS = ("First", "Middle", "Final", "Drawing")
READERS = ("ZL", "GC")
SAMPLES = ("All", "A", "B", "H1", "H2", "H3")


@dataclass(frozen=True)
class Line:
    key: tuple
    n: int
    marked: int
    flags: set


def gaps(words, seps):
    parts = groups.joined(words, seps)
    lengths = [1+len(marks) for _, marks in parts]
    valid = [None not in glyphs for glyphs, _ in parts]
    slots = []
    i = -1
    for j, sep in enumerate(seps):
        if j == 0 or sep != ",":
            i += 1
        slots.append(valid[i])
    check(sum(lengths) == len(words), "comma-linked group lengths")
    return [sep == "," for j, sep in enumerate(seps)
            if j and sep in (",", ".") and slots[j-1] and slots[j]]


def positions(loci, i):
    def first(j):
        return (not j or loci[j]["pstart"] or loci[j-1]["pend"]
                or loci[j]["page"] != loci[j-1]["page"])
    flags = set()
    if first(i):
        flags.add("First")
    if i == len(loci)-1 or first(i+1):
        flags.add("Final")
    return flags or {"Middle"}


def expectation(lengths, m):
    n = sum(lengths)
    total = comb(n, m)
    if m < 2:
        return 0.
    return sum(total-comb(n-s, m)-s*comb(n-s, m-1) for s in lengths)/total


def repeated(slots, chosen):
    return sum(v >= 2 for v in Counter(slots[i] for i in chosen).values())


def exchange(lengths, m, rng):
    if m < 2 or max(lengths) < 2:
        return np.zeros(N, dtype=int)
    slots = [j for j, n in enumerate(lengths) for _ in range(n)]
    indices = range(len(slots))
    draws = np.array([repeated(slots, rng.sample(indices, m)) for _ in range(N)])
    check(abs(draws.mean()-expectation(lengths, m)) <= 6*draws.std()/sqrt(N)+1e-10, "exchange mean")
    return draws


def percentile(values, q):
    x = (len(values)-1)*q
    i = int(x)
    if i == x or values[i] == values[i+1]:
        return values[i]
    return values[i]+(values[i+1]-values[i])*(x-i)


def ratio(pages):
    values = np.array(pages, dtype=float)
    n = len(pages)
    rng = Random(735)
    draws = np.array([rng.choices(range(n), k=n) for _ in range(2000)])
    sums = values[draws].sum(axis=1)
    check(np.allclose(sums[0], [sum(pages[i][j] for i in draws[0]) for j in range(2)]), "page sums")
    with np.errstate(divide="ignore", invalid="ignore"):
        a, b = values.sum(axis=0)
        v = sums[:, 0]/sums[:, 1]
        v = np.sort(v[~np.isnan(v)])
        if not len(v):
            return (np.nan,)*3+(2000,)
        return a/b, percentile(v, .025), percentile(v, .975), 2000-len(v)


def mh(cells):
    stats = ratio([(a*d/sum(c), b*f/sum(c)) for c in cells for a, b, f, d in [c]])
    check(isnan(stats[0]) or isclose(stats[0], groups.gaps.mh(cells), rel_tol=1e-12), "T680 MH")
    return stats


def decision(first, second, agreement):
    if all(v[1] > 1 for v in (first, second, agreement)):
        return "line-level"
    if all(v[1] <= 1 <= v[2] for v in (first, second)):
        return "single gaps"
    return "mixed"


def fixture(fault):
    w = ("a", "ch", "d", None, "l", "y", "s", "o")
    seps = ("", ",", ",", ".", ",", ".", "-", ".")
    check(gaps(w, seps) == [True, True, False], "group and drawing exclusions")
    single = [dict(pstart=False, pend=False, page=p) for p in "aaab"]
    check([positions(single, i) for i in range(4)] == [
        {"First"}, {"Middle"}, {"Final"}, {"First", "Final"}], "paragraph roles")
    slots = [0, 0, 1, 1, 1, 2]
    for m in range(7):
        avg = fmean(repeated(slots, v) for v in combinations(range(6), m))
        check(isclose(avg, expectation([2, 3, 1], m)+(fault == "exchange")), "exact expectation")
    exchange([2, 3, 1], 3, Random(735))
    check(np.allclose(ratio([(0, 2), (6, 1 if fault != "page" else 2)])[:3], (2, 0, 6)), "page weights")
    check(isclose(mh([(4, 2, 1, 3), (1, 1, 1, 2 if fault != "odds" else 1)])[0], 4), "known MH")
    high, touch = (2, 1.1, 3), (2, 1 if fault != "edge" else 1.1, 3)
    check([decision(high, high, high), decision(high, high, touch), decision(touch, touch, high)]
          == ["line-level", "mixed", "single gaps"], "decision boundaries")
    print("Synthetic grouping, roles, enumeration, exchange, page weights, odds and decision passed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("control", "score"))
    parser.add_argument("--mutate", choices=("exchange", "page", "odds", "edge"))
    args = parser.parse_args(sys.argv[5:])
    from io import StringIO
    from contextlib import redirect_stdout
    with redirect_stdout(StringIO()) as buf:
        fixture(args.mutate)
    if args.mode == "control":
        print(buf.getvalue(), end="")
    else:
        check(buf.getvalue() == (joins.ROOT / "t735/control.txt").read_text(), "control changed")
        report(Path(sys.argv[1]), Path(sys.argv[4]))
