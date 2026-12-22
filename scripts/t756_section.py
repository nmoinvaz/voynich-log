"""Pool comparisons within sections, rebuilding strata for every page draw."""
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from functools import lru_cache
from io import StringIO
from itertools import accumulate
from math import isclose, isnan
from pathlib import Path
from random import Random
import argparse
import sys
import numpy as np

ARGS = sys.argv[5:]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t755_old as early
from t755_old import check, stats, row, table, show, fmt
import t753_gaps as length

OUT = early.ROOT.parent / "t756"
FAMILIES = {"Older": (early.READERS, 2.), "Length": (length.old.READERS, 1.5)}


def strata(frame, sec):
    groups = defaultdict(dict)
    for (page, pair), counts in frame.items():
        groups[sec[page], pair][page] = counts
    return groups


def pool(groups):
    return {key: tuple(map(sum, zip(*records.values()))) for key, records in groups.items()}


def assign(sizes, k, rng):
    positions = sorted(rng.sample(range(sum(sizes)), k))
    i = 0
    result = []
    for end in accumulate(sizes):
        before = i
        while i < len(positions) and positions[i] < end:
            i += 1
        result.append(i-before)
    check(sum(result) == k and all(0 <= x <= n for x, n in zip(result, sizes)), "page allocation")
    return result


def sample(slots, totals, odds, rng):
    synthetic = {}
    for key, per_page in slots.items():
        n, h, m = totals[key]
        counts, mass = zip(*stats.distribution(n, h, m, odds))
        k = rng.choices(counts, weights=mass)[0]
        pos = assign([a for a, _ in per_page.values()], k, rng)
        neg = assign([b for _, b in per_page.values()], m-k, rng)
        synthetic[key] = {page: (x, a-x, y, b-y)
                          for (page, (a, b)), x, y in zip(per_page.items(), pos, neg, strict=True)}
    check({k: stats.margins(v) for k, v in pool(synthetic).items()} == totals, "synthetic margins")
    return synthetic


@lru_cache(maxsize=None)
def weights(n):
    rng = Random(756)
    return np.array([np.bincount(rng.choices(range(n), k=n), minlength=n) for _ in range(2000)], dtype=float)


def estimate(groups, pages, fault=None):
    full = pool(groups)
    # A group missing an exposure or outcome cannot contribute in a page resample.
    usable = [key for key, (a, b, c, d) in full.items() if a*d+b*c]
    cube = np.zeros((len(pages), len(usable), 4))
    for j, key in enumerate(usable):
        for page, cell in groups[key].items():
            cube[pages[page], j] = cell
    w = weights(len(pages))
    draws = np.vstack([np.ones(len(pages)), w])
    if fault == "page":
        draws = np.minimum(draws, 1)
    values = draws @ cube.reshape(len(pages), -1)
    a, b, c, d = values.reshape(len(draws), len(usable), 4).transpose(2, 0, 1)
    n = a+b+c+d
    n[n == 0] = 1
    with np.errstate(invalid="ignore", divide="ignore"):
        ratios = (a*d/n).sum(axis=1)/(b*c/n).sum(axis=1)
    for j in (0, 1, 2, 2000):
        mult = np.ones(len(pages)) if j == 0 else w[j-1]
        literal = [tuple(sum(int(mult[pages[p]])*v[i] for p, v in cells.items()) for i in range(4))
                   for cells in groups.values()]
        if not any(a*d+b*c for a, b, c, d in literal):
            check(isnan(ratios[j]), "empty stratum")
        else:
            check(isclose(ratios[j], stats.old.groups.gaps.mh(literal), rel_tol=1e-12),
                  "rebuilt cross-products")
    real = ratios[0]
    valid = np.sort(ratios[1:][~np.isnan(ratios[1:])])
    ends = [stats.old.percentile(valid, q) if len(valid) else float("nan") for q in (.025, .975)]
    return real, *ends, 2000-len(valid), int(np.isinf(valid).sum())


def fixture(fault):
    early.fixture(None if fault == 'page' else fault)
    length.fixture(None if fault == 'page' else fault)
    cells = {("p", 7): (4, 1, 0, 0), ("q", 7): (0, 0, 2, 3), ("r", 7): (0, 3, 2, 0)}
    groups = strata(cells, {"p": "A", "q": "B" if fault == "section" else "A", "r": "B"})
    check(pool(groups) == {("A", 7): (4, 1, 2, 3), ("B", 7): (0, 3, 2, 0)}, "section pooling")
    ratio = estimate(groups, {"p": 0, "q": 1, "r": 2}, fault)
    check(isclose(ratio[0], 1.2/1.4) and ratio[3] > 0 and ratio[2] >= 6, "page fixture")
    check(estimate({1: {"a": (0, 1, 0, 2)}}, {"a": 0})[3] == 2000, "no support")
    slots = {1: {"p": (2, 0), "q": (1, 2)}}
    rng = Random(1756)
    draws = Counter()
    for _ in range(300):
        drawn = sample(slots, {1: (5, 3, 2)}, 2., rng)
        draws[drawn[1]["p"][0]] += 1
    check(set(draws) == {0, 1, 2} and assign([1, 0, 2], 3, rng) == [1, 0, 2], "placement support")


def sources(repo, dl):
    raw = repo / "voynich_20261028/data/ZL3b-n.txt"
    meta, _ = length.old.iv.read(raw)
    sec = {p: h.get("L") if h.get("L") in ("A", "B") else "Other" for p, h in meta.items()}
    with redirect_stdout(StringIO()) as buf:
        data = early.audit(repo, dl)
    previous = (early.ROOT / "gate.md").read_text()
    check(previous.startswith(buf.getvalue()), "T755 alignments")
    for name, lines in data.items():
        frame = early.frame_for(lines)
        n, h, m = map(sum, zip(*frame.values()))
        summary = [name, n, h, n-h, m, *early.support(frame)]
        check("| " + " | ".join(map(str, summary))+" |" in previous, "T755 margins")
        yield name, lines, frame, sec
    previous = (length.OUT / "gate.md").read_text()
    for name, gaps in length.inputs(repo, dl):
        frame, audit = length.material(gaps, "Length")
        summary = ["Length", name, audit[0], audit[None], audit[1], *length.support(frame)]
        check("| " + " | ".join(map(str, summary))+" |" in previous, "T753 margins")
        yield name, gaps, frame, sec


def gate(records):
    print("# T756 · Controls before section estimates")
    table("Fixed margins", "Reader Pages Gaps Exposed Outcomes Strata Both-groups Informative")
    ready = {}
    for name, (_, frame, sec) in records.items():
        groups = strata(frame, sec)
        pages = {p: j for j, p in enumerate(dict.fromkeys(p for p, _ in frame))}
        totals = pool(groups)
        # Discard page-level outcomes before generating the synthetic counts.
        slots = {k: {p: (h, n-h) for p, (n, h, m) in vals.items()} for k, vals in groups.items()}
        ready[name] = pages, totals, slots
        row(name, len(pages), *map(sum, zip(*totals.values())), len(totals),
            sum(0 < h < n for n, h, m in totals.values()),
            sum(0 < h < n and 0 < m < n for n, h, m in totals.values()))
    table("Planted estimates", "Family Reader Odds Trial Planted Expected MH Low High Empty Infinite Hit")
    hits = Counter()
    for family, (readers, odds) in FAMILIES.items():
        rng = Random(1756)
        for name in readers:
            pages, totals, slots = ready[name]
            for i in range(20):
                synthetic = sample(slots, totals, odds, rng)
                mean = stats.null_counts(pool(synthetic))
                ratio = estimate(synthetic, pages)
                hit = ratio[1] > 1
                hits[name] += int(hit)
                row(family, name, odds, i+1, sum(c[0] for c in pool(synthetic).values()), fmt(mean),
                    *show(ratio), ratio[-1], "yes" if hit else "no")
    table("Gate", "Family Reader Detections Required Family-status")
    for family, (readers, _) in FAMILIES.items():
        ok = min(hits[r] for r in readers) >= 16
        for name in readers:
            row(family, name, hits[name], 16, "passed" if ok else "untestable")
    return hits


def report(records, hits):
    print("# T756 · Older joins and word lengths by section")
    table("Pooled estimates", "Family Reader Exposed-yes Exposed Rate Reference-yes Reference Rate MH Low High Empty Infinite")
    details = []
    for family, (readers, _) in FAMILIES.items():
        passed = min(hits[name] for name in readers) >= 16
        if family == "Length" and not passed:
            continue
        intervals = []
        for name in readers:
            data, margins, sec = records[name]
            if family == "Older":
                observed = early.frame_for(data, observed=True)
            else:
                observed, _ = length.material(data, "Length", True)
            check({key: list(stats.margins(v)) for key, v in observed.items()} == margins, "source margins")
            groups = strata(observed, sec)
            pages = {p: j for j, p in enumerate(dict.fromkeys(p for p, _ in observed))}
            ratio = estimate(groups, pages)
            intervals.append(ratio)
            cells = pool(groups)
            crude = stats.old.shares(cells.values())[:6]
            check(crude == stats.old.shares(observed.values())[:6], "raw counts preserved")
            if family == "Older":
                prefix = "| " + " | ".join(map(str, (name, "Both", *crude))) + " |"
                check(prefix in (early.ROOT / "tables.md").read_text(), "older raw counts")
            row(family, name, *crude, *show(ratio), ratio[-1])
            ad = sum(a*d > 0 for a, b, c, d in cells.values())
            bc = sum(b*c > 0 for a, b, c, d in cells.values())
            details.append((family, name, len(pages), len(cells), ad, bc, fmt(stats.null_counts(cells))))
        if family == "Older":
            verdict = early.power.call([hits[r] for r in readers], intervals)
    print(f"\nPrimary decision — {verdict}.")
    table("Contributions", "Family Reader Pages Strata Positive-ad Positive-bc Expected")
    for result in details:
        row(*result)
    print("\nOlder compares joins at two commas with joins at two periods.")
    print("Length compares doubtful marks at common joins with marks at unseen joins.")
    print("Positive-ad and Positive-bc count strata contributing to numerator and denominator.")
    print("Expected is the exposed outcome count at unit conditional odds.")
    print("Empty counts undefined draws. Infinite counts draws with only a positive numerator.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("gate", "score", "fixture"))
    parser.add_argument("--mutate", choices=("page", "section", "plant", "unit", "local", "gate"))
    args = parser.parse_args(ARGS)
    fixture(args.mutate)
    if args.mode == "fixture":
        return
    records = {name: (data, frame, sec) for name, data, frame, sec in sources(Path(sys.argv[1]), Path(sys.argv[4]))}
    with redirect_stdout(StringIO()) as buf:
        hits = gate(records)
    if args.mode == "gate":
        print(buf.getvalue(), end="")
    else:
        check((OUT / "gate.md").read_text() == buf.getvalue()+("!" if args.mutate == "gate" else ""),
              "frozen gate")
        report(records, hits)


if __name__ == "__main__":
    main()
