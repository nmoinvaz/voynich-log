"""T758: lexical doubt odds on section by glyph-pair strata, with and without length bins.

Usage: t758_odds.py REPO BIBLES SCRIPTS DL {gate|score} [--mutate=order|edge|seed]
"""
import argparse
from collections import Counter
from contextlib import redirect_stdout
from functools import lru_cache
from io import StringIO
from math import log
from pathlib import Path
from random import Random
import sys
from unittest.mock import patch

import numpy as np

ARGS = sys.argv[5:]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t756_section as section
import t753_gaps as length
import t749_gaps as base
from t753_gaps import old, stats, check, table, row
from t755_old import show, fmt

RESULTS = base.ROOT.parent
OUT = RESULTS / "t758"
VARIANTS = {"a": "Own", "b": "Length", "c": "Combined"}  # T753 names; "Own" is no bins, own list
READERS = old.READERS


@lru_cache(maxsize=None)
def weights(n):
    rng = Random(758)
    return np.array([np.bincount(rng.choices(range(n), k=n), minlength=n) for _ in range(2000)], dtype=float)


def estimate(groups, pages):
    with patch.object(section, "weights", weights):
        return section.estimate(groups, pages)


def page_order(frame):
    return {p: j for j, p in enumerate(dict.fromkeys(p for p, _ in frame))}


def decision(passed, est, fault=None):
    if not (passed["a"] and passed["b"]):
        return "untestable"
    above = all(est["a", r][1] > est["b", r][0] for r in READERS)
    if fault == "edge":
        overlap = all(est["a", r][1] < est["b", r][2] and est["b", r][1] < est["a", r][2] for r in READERS)
    else:
        overlap = all(est["a", r][1] <= est["b", r][2] and est["b", r][1] <= est["a", r][2] for r in READERS)
    if fault == "order" and overlap:
        return "strata explain the drop"
    if above:
        return "length explains part"
    return "strata explain the drop" if overlap else "mixed"


def share(a, b, start):
    return (log(a) - log(b)) / (log(start) - log(b))


def fixture(fault):
    section.fixture(None)
    both = {"a": True, "b": True}
    ends = lambda a, b: {(v, r): x for v, x in (("a", a), ("b", b)) for r in READERS}
    check(decision({"a": True, "b": False}, {}, fault) == "untestable", "gate comes first")
    check(decision(both, ends((3, 2.5, 4), (2, 1.5, 2.8)), fault) == "length explains part", "above wins over overlap")
    check(decision(both, ends((2.4, 1.9, 3), (2, 1.5, 2.8)), fault) == "strata explain the drop", "overlap")
    check(decision(both, ends((3.5, 2, 4), (1.5, 1.2, 2)), fault) == "length explains part", "above, touching")
    check(decision(both, ends((2.5, 2, 4), (2, 1.5, 2)), fault) == "strata explain the drop", "shared endpoint")
    check(decision(both, ends((1.2, 1.1, 1.3), (2, 1.5, 2.8)), fault) == "mixed", "below")
    mixed = ends((3, 2.5, 4), (2, 1.5, 2.8))
    mixed["a", "GC"] = (1.2, 1.1, 1.3)
    check(decision(both, mixed, fault) == "mixed", "one reading each way")
    check(np.isclose(share(2, 2, 8), 0) and np.isclose(share(8, 2, 8), 1) and np.isclose(share(4, 2, 8), .5), "share")
    draws = weights(40)
    check(draws.shape == (2000, 40) and (draws.sum(axis=1) == 40).all(), "page draws")
    check(not np.array_equal(section.weights(40) if fault == "seed" else draws, section.weights(40)), "own bootstrap seed")


def sources(repo, dl):
    raw = repo / "voynich_20261028/data/ZL3b-n.txt"
    meta, _ = length.old.iv.read(raw)
    sec = {p: h.get("L") if h.get("L") in ("A", "B") else "Other" for p, h in meta.items()}
    return dict(length.inputs(repo, dl)), sec


def has_row(path, cells):
    return "| " + " | ".join(map(str, cells)) + " |" in path.read_text()


def prepare(repo, dl, records, sec):
    originals = {name: (frame, audit) for name, frame, audit in base.material(repo, dl)}
    ready = {}
    for variant, name in VARIANTS.items():
        for reader in READERS:
            frame, audit = length.material(records[reader], name)
            if variant == "a":
                check((frame, audit) == originals[reader], "T749 page by pair margins")
            else:
                line = [name, reader, audit[0], audit[None], audit[1], *length.support(frame)]
                check(has_row(length.OUT / "gate.md", line), "T753 margins")
            groups = section.strata(frame, sec)
            totals = section.pool(groups)
            slots = {k: {p: (h, n - h) for p, (n, h, m) in vals.items()} for k, vals in groups.items()}
            ready[variant, reader] = frame, audit, page_order(frame), totals, slots
    return ready


def gate(ready):
    print("# T758 · Controls before new odds")
    table("Fixed margins", "Variant Reader Pages Gaps Exposed Outcomes Strata Both-groups Informative")
    for (variant, reader), (_, _, pages, totals, _) in ready.items():
        row(variant, reader, len(pages), *map(sum, zip(*totals.values())), len(totals),
            sum(0 < h < n for n, h, m in totals.values()),
            sum(0 < h < n and 0 < m < n for n, h, m in totals.values()))
    table("Planted odds of 1.5", "Variant Reader Copy Planted Expected MH Low High Empty Infinite Hit")
    theirs = (section.OUT / "gate.md").read_text()
    hits = Counter()
    for variant in VARIANTS:
        rng = Random(1756)
        for reader in READERS:
            _, _, pages, totals, slots = ready[variant, reader]
            expected = None
            for copy in range(1, 21):
                synthetic = section.sample(slots, totals, 1.5, rng)
                pooled = section.pool(synthetic)
                expected = expected or fmt(stats.null_counts(pooled))
                ratio = estimate(synthetic, pages)
                planted = sum(c[0] for c in pooled.values())
                if variant == "b":
                    # Same copies as T756, so its marks and point estimate must reappear.
                    seen = f"| Length | {reader} | 1.5 | {copy} | {planted} | {expected} | {fmt(ratio[0])} |"
                    check(seen in theirs, "T756 planted copy")
                hit = ratio[1] > 1
                hits[variant, reader] += int(hit)
                row(variant, reader, copy, planted, expected, *show(ratio), ratio[-1], "yes" if hit else "no")
    table("Gate", "Variant ZL GC Required-each Status")
    passed = {}
    for variant in VARIANTS:
        counts = [hits[variant, r] for r in READERS]
        passed[variant] = min(counts) >= 16
        row(variant, *counts, 16, "passed" if passed[variant] else "untestable")
    return passed


def published(path, reader):
    for line in path.read_text().splitlines():
        cells = [c.strip() for c in line.strip("|").split("|")]
        if cells[:2] == ["All", reader]:
            return float(cells[8]), float(cells[9]), float(cells[10])
    raise ValueError(f"no pooled row for {reader}")


def theirs_b(reader):
    for line in (section.OUT / "tables.md").read_text().splitlines():
        cells = [c.strip() for c in line.strip("|").split("|")]
        if cells[:2] == ["Length", reader]:
            return cells
    raise ValueError(f"no T756 row for {reader}")


def report(repo, dl, records, sec, ready, passed):
    print("# T758 · Lexical doubt odds with and without length bins")
    table("Pooled estimates", "Variant Reader Common-marks Common-gaps Common-rate Never-marks Never-gaps Never-rate MH Low High Empty Infinite")
    est, details = {}, []
    for variant, name in VARIANTS.items():
        if not passed[variant]:
            continue
        for reader in READERS:
            _, audit, pages, totals, _ = ready[variant, reader]
            observed, seen = length.material(records[reader], name, True)
            check(seen == audit and {k: list(stats.margins(v)) for k, v in observed.items()} == ready[variant, reader][0], "margins")
            groups = section.strata(observed, sec)
            cells = section.pool(groups)
            check({k: stats.margins(v) for k, v in cells.items()} == totals, "pooled margins")
            ratio = estimate(groups, pages)
            est[variant, reader] = ratio
            crude = stats.old.shares(cells.values())[:6]
            if variant == "b":
                line = theirs_b(reader)
                check(line[2:9] == [*map(str, crude), fmt(ratio[0])], "T756 point estimate")
            row(variant, reader, *crude, *show(ratio), ratio[-1])
            details.append((variant, reader, len(pages), len(cells), sum(a * d > 0 for a, b, c, d in cells.values()),
                            sum(b * c > 0 for a, b, c, d in cells.values()), fmt(stats.null_counts(cells))))
    before = {}
    for reader, frame, _ in base.material(repo, dl, True):
        before[reader] = stats.estimate(frame)
        want = published(base.ROOT / "tables.md", reader)
        check(all(np.isclose(x, y, atol=1e-6, rtol=0) for x, y in zip(before[reader][:3], want)), "T749 odds")
    print(f"\nDecision — {decision(passed, est)}.")
    table("Ladder", "Step Strata Length-bins Word-list ZL ZL-low ZL-high GC GC-low GC-high")
    rows = [("T749", "page by pair", "no", "own", [before[r] for r in READERS])]
    rows += [(v, "section by pair", "no" if v == "a" else "yes", "IT2a" if v == "c" else "own",
              [est[v, r] for r in READERS]) for v in VARIANTS if passed[v]]
    for step, strata, bins, words, ratios in rows:
        row(step, strata, bins, words, *[fmt(x) for ratio in ratios for x in ratio[:3]])
    if passed["a"] and passed["b"]:
        table("Share of the drop", "Reader T749 a b Drop-in-log Strata-part Length-part Length-share")
        for reader in READERS:
            start, a, b = before[reader][0], est["a", reader][0], est["b", reader][0]
            row(reader, fmt(start), fmt(a), fmt(b), fmt(log(start) - log(b)), fmt(log(start) - log(a)),
                fmt(log(a) - log(b)), fmt(share(a, b, start)))
    table("Contributions", "Variant Reader Pages Strata Positive-ad Positive-bc Expected")
    for values in details:
        row(*values)
    table("Comparable gaps, added after the result",
          "Variant Reader Common-gaps Common-comparable Never-gaps Never-comparable")
    for (variant, reader), (_, _, _, totals, _) in ready.items():
        mixed = [(n, h) for n, h, m in totals.values() if 0 < h < n]
        row(variant, reader, sum(h for n, h, m in totals.values()), sum(h for n, h in mixed),
            sum(n - h for n, h, m in totals.values()), sum(n - h for n, h in mixed))
    print("\nA gap is comparable when its stratum holds both common and never-seen joins.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("gate", "score"))
    parser.add_argument("--mutate", choices=("order", "edge", "seed"))
    args = parser.parse_args(ARGS)
    fixture(args.mutate)
    repo, dl = Path(sys.argv[1]), Path(sys.argv[4])
    records, sec = sources(repo, dl)
    with redirect_stdout(StringIO()) as buf:
        ready = prepare(repo, dl, records, sec)
        passed = gate(ready)
    if args.mode == "gate":
        print(buf.getvalue(), end="")
    else:
        check((OUT / "gate.md").read_text() == buf.getvalue(), "gate changed")
        report(repo, dl, records, sec, ready, passed)


if __name__ == "__main__":
    main()
