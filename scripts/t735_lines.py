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


def read(repo, dl):
    joins.lines.gc.shares.old.vx.setup(repo, dl)
    data, counts = {}, []
    for name, path, mapping in [
        ("ZL", repo / "voynich_20261028/data/ZL3b-n.txt", None),
        ("GC", dl / "ivtff/GC2a-n.txt", joins.lines.gc.mapping.tables()["GC"])
    ]:
        meta, loci = iv.read(path)
        loci = [r for r in loci if r["ltype"].startswith("P")]
        _, words = joins.lines.read(path, mapping)
        flags = {(r["page"], r["num"]): (positions(loci, i), r["seps"]) for i, r in enumerate(loci)}
        original = sum(r["seps"].count(",") for r in loci)
        check(original == {"ZL": 2460, "GC": 2242}[name], "T680 inventory")
        if name == "ZL":
            headers, frame = meta, flags
        pages = defaultdict(dict)
        missing = empty = 0
        for k, (_, zl_seps) in frame.items():
            if k not in flags:
                missing += 1
                continue
            roles, seps = flags[k]
            trial = gaps(words[k], seps)
            if not trial:
                empty += 1
                continue
            tags = roles | ({"Drawing"} if "-" in zl_seps else set())
            pages[k[0]][k] = Line(k, len(trial), sum(trial), tags)
        rows = [r for page in pages.values() for r in page.values()]
        check(len(rows)+missing+empty == len(frame), "inventory")
        counts.append((name, len(frame), missing, empty, len(rows), original, sum(r.marked for r in rows),
                       sum(r.n for r in rows)))
        data[name] = pages
    return headers, data, counts


def simulate(pages):
    rng = Random(735)
    result = {}
    for p, lines in pages.items():
        lengths = [v.n for v in lines.values()]
        m = sum(v.marked for v in lines.values())
        obs = sum(v.marked >= 2 for v in lines.values())
        null = exchange(lengths, m, rng)
        result[p] = obs, null, expectation(lengths, m)
    return result


def fmt(x):
    return "—" if isnan(x) else "∞" if x == inf else f"{x:.6f}"


def show(stats):
    return [*map(fmt, stats[:3]), stats[3]]


def cluster(page_stats):
    count = sum(v for v, _, _ in page_stats)
    expected = sum(x for _, _, x in page_stats)
    null = np.sum([v for _, v, _ in page_stats], axis=0)
    ratio_ci = ratio([(v, arr.mean()) for v, arr, _ in page_stats])
    check(isclose(count/null.mean(), ratio_ci[0]), "ratio normalization")
    return ratio_ci, (count, fmt(null.mean()), fmt(expected), fmt(null.std()),
                      fmt((1+np.count_nonzero(null >= count))/(N+1)), *show(ratio_ci))


def cell(pairs):
    a, b, c, d = 0, 0, 0, 0
    for exposure, mark in pairs:
        a += exposure and mark
        b += exposure and not mark
        c += not exposure and mark
        d += not exposure and not mark
    return a, b, c, d


def shares(cells):
    a, b, c, d = map(sum, zip(*cells))
    return (a, a+b, fmt(a/(a+b)) if a+b else "—", c, c+d, fmt(c/(c+d)) if c+d else "—",
            fmt((a+c)/(a+b+c+d)))


def subset(headers, page, name):
    h = headers[page]
    return name == "All" or h.get("L") == name or "H"+h.get("H", "") == name


def report(repo, dl):
    headers, data, counts = read(repo, dl)
    sims = {reader: simulate(pages) for reader, pages in data.items()}
    clusters, positions_out, agreement = [], [], []
    for group in SAMPLES:
        ratios = []
        for reader, pages in data.items():
            keep = [p for p in pages if subset(headers, p, group)]
            rows = [ln for p in keep for ln in pages[p].values()]
            ci, values = cluster([sims[reader][p] for p in keep])
            ratios.append(ci)
            clusters.append((group, reader, len(keep), len(rows), sum(r.marked > 0 for r in rows), *values))
            for pos in POSITIONS:
                cells = [cell((pos in r.flags, r.marked > 0) for r in pages[p].values()) for p in keep]
                positions_out.append((group, reader, pos, *shares(cells), *show(mh(cells))))
        cells = []
        for p, page in data["ZL"].items():
            if subset(headers, p, group):
                other = data["GC"].get(p, {})
                sample = cell((v.marked > 0, other[k].marked > 0) for k, v in page.items() if k in other)
                if sum(sample):
                    cells.append(sample)
        agreed = mh(cells)
        expected = sum((a+b)*(a+c)/(a+b+c+d) for a, b, c, d in cells)
        agreement.append((group, len(cells), sum(map(sum, cells)), fmt(expected), *shares(cells), *show(agreed)))
        if group == "All":
            verdict = decision(*ratios, agreed)
    print("# T735 · Doubtful gaps by line")
    print(f"\nPooled decision — {verdict}. Subsets are descriptive. Empty counts undefined page draws.")
    for title, header, records in [
        ("Inventory", "Reading ZL-frame Missing No-gap Eligible Original-commas Used-commas Used-gaps", counts),
        ("Repeated marks", "Group Reading Pages Lines Marked At-least-two Mean Exact SD Upper-p Ratio Low High Empty",
         clusters),
        ("Same line", "Group Pages Lines Expected-both Both ZL-marked GC-if-ZL GC-only ZL-plain GC-if-plain GC-rate MH Low High Empty",
         agreement),
        ("Position", "Group Reading Position Marked Inside Rate Other-marked Outside Other-rate Overall MH Low High Empty",
         positions_out)
    ]:
        table(title, header)
        for record in records:
            row(*record)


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
