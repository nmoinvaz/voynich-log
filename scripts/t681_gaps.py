"""Compare native word boundaries on lines with identical readable glyphs."""
import argparse
from bisect import bisect_left
from fractions import Fraction
from math import prod
from pathlib import Path
from random import Random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t663_lines as lines
from t659_final import gc, glyphs, read

ROOT = Path(__file__).resolve().parents[1] / "results/t681"
NAMES = ("ZL3b", "GC2a", "IT2a")


def stream(path, table):
    meta, tokens = read(path, table)
    _, loci = gc.iv.read(path)
    seps = {(loc["page"], loc["num"]): tuple(loc["seps"])
            for loc in loci if loc["ltype"].startswith("P")}
    return {k: (words, seps[k], meta[k[0]].get("L")) for k, words in tokens.items()}


def eligible(zl, section, blocks, mutation):
    keys = iter(k for k, (_, _, s) in zl.items() if s == section)
    kept, rows = [], []
    for page, block, vocab in blocks:
        flags = [lines.boundary(block, i, vocab) for i in range(len(block))]
        for i, (_, words) in enumerate(block):
            key = next(keys)
            if key[0] != page or zl[key][0] != words:
                raise ValueError("line order changed")
            if flags[i][1]:
                words = words[1:]
            if not words or not words[-1] or i+1 == len(block):
                continue
            after = block[i+1][1]
            if flags[i+1][1] or not after or not after[0]:
                continue
            sizes = tuple(len(glyphs(w)) for w in words if w)
            if len(sizes) >= 4:
                rows.append((page, sizes, bool(words[0]), words[-1].endswith("m")))
                kept.append(key)
    if mutation == "lines":
        rows.pop()
    if (next(keys, None) or rows != lines.collect(blocks, False)[0]
            or len(rows) != {"A": 829, "B": 1432}[section]):
        raise ValueError("T667 eligibility failed")
    return kept


def sequence(line):
    words = line[0]
    if not words or not all(words):
        return None
    return tuple(g for w in words for g in glyphs(w))


def inventory(repo, dl, mutation):
    data = repo / "voynich_20261028/data"
    blocks = lines.voynich(repo, dl)
    groups = dict([next(blocks), next(blocks)])
    table = gc.mapping.tables()["GC"]
    gc.fixture(table)
    zl = stream(data / "ZL3b-n.txt", None)
    others = [stream(dl / "ivtff/GC2a-n.txt", table), stream(data / "IT2a-n.txt", None)]
    matched = {name: [] for name in NAMES[1:]}
    report = ["## Frozen line inventory", "",
              "| ZL section | T667 lines | Other | Paired | Fully readable | Same glyphs |",
              "|---|---:|---|---:|---:|---:|"]
    for section in "AB":
        keys = eligible(zl, section, groups["ZL3b-" + section], mutation)
        for name, other in zip(NAMES[1:], others):
            paired = [k for k in keys if k in other]
            readable = [k for k in paired if sequence(zl[k]) and sequence(other[k])]
            same = [k for k in readable if sequence(zl[k]) == sequence(other[k])]
            matched[name].extend((zl[k], other[k]) for k in same)
            report.append(f"| {section} | {len(keys)} | {name} | {len(paired)} | "
                          f"{len(readable)} | {len(same)} |")
    return "\n".join(report), matched


def gaps(pair, plain=False, earlier=False):
    (words, seps, _), (other, marks, _) = pair
    offset, boundaries = 0, {}
    for w, s in zip(other, marks):
        boundaries[offset] = s
        offset += len(glyphs(w))
    target = len(words) - 1 - earlier
    if target < 1:
        return ()
    obs, offset = [], 0
    for i, w in enumerate(words[:-1], 1):
        units = glyphs(w)
        offset += len(units)
        valid = seps[i] in ((".",) if plain else (".", ",")) and boundaries.get(offset) != "-"
        if not valid:
            if i == target:
                return ()
            continue
        g = units[-1]
        kind = 0 if g == "o" else 1 if g in ("y", "n", "r", "l", "m", "s", "g") else 2
        obs.append((kind, offset not in boundaries, i == target))
    return obs


class Margins:
    """The three target counts determine all four cells in each stratum."""

    def __init__(self, rows):
        self.n, self.t, self.m, self.fixed = [[0]*3 for _ in range(4)]
        self.variable = []
        for row in rows:
            k, = [j for j, _, target in row if target]
            size, count = 0, 0
            for j, flag, target in row:
                self.n[j] += 1
                self.m[j] += flag
                self.t[j] += target
                if j == k:
                    size += 1
                    count += flag
            if 0 < count < size:
                self.variable.append((k, size, count))
            elif count:
                self.fixed[k] += 1
        scale = prod(n for n in self.n if n)
        self.weights = [scale // n if n else 0 for n in self.n]

    def cells(self, hits):
        return [(a, t-a, m-a, n-t-m+a) for a, t, m, n in zip(hits, self.t, self.m, self.n)]

    def odds(self, hits):
        top = bottom = 0
        for (a, b, c, d), w in zip(self.cells(hits), self.weights):
            top += a*d*w
            bottom += b*c*w
        return Fraction(top, bottom) if bottom else float("inf" if top else "nan")

    def shuffle(self, rng, moves=None):
        hits = self.fixed.copy()
        for k, size, count in self.variable:
            if rng.randrange(size) < count:
                hits[k] += 1
            elif moves is not None:
                moves.append(k)
        return hits

    def null(self):
        rng = Random(681)
        return sorted(self.odds(self.shuffle(rng)) for _ in range(10000))


def pvalue(null, odds):
    if odds != odds:
        return float("nan")
    return (len(null) + 1 - bisect_left(null, odds)) / (len(null) + 1)


def call(odds, p):
    if odds != odds:
        return "uninformative"
    if odds >= 1.5 and p < .01:
        return "crowding"
    return "none" if odds < Fraction(6, 5) or p > .05 else "undecided"


def exact_tail(rows, odds, mutate=False):
    """Cross-check the primary simulation with independent integer convolutions."""
    states = {(0, 0, 0): 1}
    denominator = 1
    table = [[0]*4 for _ in range(3)]
    for row in rows:
        for k, flag, target in row:
            table[k][2*int(not target) + int(not flag)] += 1
            if target:
                group = k
        pool = [flag for k, flag, _ in row if k == group]
        m = sum(pool)
        denominator *= len(pool)
        update = {}
        for state, weight in states.items():
            for increment, ways in [(0, len(pool)-m), (1, m)]:
                if ways:
                    dest = list(state)
                    dest[group] += increment
                    dest = tuple(dest)
                    update[dest] = update.get(dest, 0) + weight*ways
        states = update
    tail = 0
    for state, weight in states.items():
        diff = 0
        for h, (a, b, c, d) in zip(state, table):
            delta = h-a
            diff += (h*(d+delta) - odds*(b-delta)*(c-delta))/(a+b+c+d or 1)
        if diff > 0 or (not mutate and diff == 0):
            tail += weight
    return Fraction(tail, denominator)


def fixture(mutation):
    base = (("cho", "y", "r", "m", "l"), ("", ".", ",", "-", "."), "A")
    other = (("choy", "r", "ml"), ("", ".", "-"), "A")
    if mutation == "separator":
        other = base
    if (sequence(base) != sequence(other)
            or gaps((base, other)) != [(0, True, False), (1, False, False), (1, True, True)]
            or gaps((base, other), plain=True) != [(0, True, False), (1, True, True)]
            or gaps((base, other), earlier=True) or gaps((other, base))):
        raise ValueError("boundary fixture failed")
    rows = [[(0, 1, 1), (0, 0, 0), (0, 0, 0)], [(0, 0, 1), (0, 1, 0), (0, 0, 0)],
            [(1, 1, 1), (1, 1, 0)], [(1, 1, 1)] + [(1, 0, 0)]*4, [(1, 0, 1)]]
    test = Margins(rows)
    if mutation == "odds":
        test.weights[0] = 0
    if test.odds([1, 2, 0]) != Fraction(36, 7):
        raise ValueError("stratified odds fixture failed")
    if exact_tail(rows, Fraction(36, 7), mutation == "ties") != Fraction(1, 9):
        raise ValueError("exact exchange tail failed")
    if mutation == "pool":
        test.variable.pop()
    if test.variable != [(0, 3, 1), (0, 3, 1), (1, 5, 1)] or test.fixed != [0, 1, 0]:
        raise ValueError("exchange fixture failed")


def controls(matched, margins, null, mutation):
    print("## Self comparison\n\n| Reading | Gaps | Disagreements |\n|---|---:|---:|")
    sources = [("ZL3b on GC sample", "GC2a", 0), ("ZL3b on IT sample", "IT2a", 0),
               ("GC2a", "GC2a", 1), ("IT2a", "IT2a", 1)]
    for label, name, index in sources:
        rows = [gaps((pair[index], pair[1-index if mutation == "self" else index]))
                for pair in matched[name]]
        total = sum(map(len, rows))
        disagree = sum(flag for row in rows for _, flag, _ in row)
        print(f"| {label} | {total} | {disagree} |")
        if not total or disagree:
            raise ValueError("self agreement failed")
    rng = Random(68101)
    false = found = 0
    print("\n## Exchanges and plants\n\n| Trial | Null OR | p | Moves | Plant OR | p |")
    print("|---:|---:|---:|---:|---:|---:|")
    for i in range(20):
        moves = []
        hits = margins.shuffle(rng, moves)
        start = odds = margins.odds(hits)
        p = pvalue(null, start)
        rng.shuffle(moves)
        used = 0
        for k in moves:
            if odds >= 2 or mutation == "plant":
                break
            hits[k] += 1
            used += 1
            odds = margins.odds(hits)
        planted = pvalue(null, odds)
        false += (planted if mutation == "null" else p) < .01
        found += odds >= 2 and call(odds, planted) == "crowding"
        print(f"| {i+1} | {float(start):.4f} | {p:.5f} | {used} | {float(odds):.4f} | {planted:.5f} |")
    print(f"\nDetected {found}/20 plants. Unplanted p below .01 in {false}/20 exchanges.")
    if found < 18 or false > 1:
        raise ValueError("plant or exchange control failed")


def measure(matched, mutation):
    primary = [row for pair in matched["GC2a"] if (row := gaps(pair))]
    margins = Margins(primary)
    null = margins.null()
    controls(matched, margins, null, mutation)
    print("\n## Comparison\n\n| Base vs other | Lines | Variable | Target D | Other D | Other gaps | OR | p |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|")
    details = []
    for label in ("ZL vs GC", "ZL plain", "GC vs ZL", "Earlier", "A", "B", "ZL vs IT"):
        if label == "ZL vs GC":
            rows = primary
        else:
            pairs = matched["IT2a" if label == "ZL vs IT" else "GC2a"]
            rows = [row for pair in pairs if label not in ("A", "B") or pair[0][2] == label
                    if (row := gaps(pair[::-1] if label == "GC vs ZL" else pair,
                                    label == "ZL plain", label == "Earlier"))]
            margins = Margins(rows)
            null = margins.null()
        hits = [0]*3
        for row in rows:
            for k, flag, target in row:
                hits[k] += flag and target
        odds = margins.odds(hits)
        p = pvalue(null, odds)
        if label == "ZL vs GC":
            decision = call(odds, p)
            exact = exact_tail(rows, odds)
        print(f"| {label} | {len(rows)} | {len(margins.variable)} | {sum(hits)} | "
              f"{sum(margins.m)-sum(hits)} | {sum(margins.n)-len(rows)} | {float(odds):.4f} | {p:.5f} |")
        for name, (a, b, c, d) in zip(("o", "closer", "other"), margins.cells(hits)):
            details.append(f"| {label} | {name} | {a} | {b} | {c} | {d} |")
    print(f"\nPrimary decision — {decision}.\n")
    print(f"Post hoc check of the primary inclusive tail by convolution — {float(exact):.7f}.\n")
    print("## Counts by left glyph\n\n| Comparison | Class | Target D | Target agree | Other D | Other agree |")
    print("|---|---|---:|---:|---:|---:|")
    print("\n".join(details))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--inventory", action="store_true")
    parser.add_argument("--mutate",
                        choices=("lines", "separator", "odds", "pool", "ties", "self", "plant", "null"))
    args = parser.parse_args(sys.argv[5:])
    fixture(args.mutate)
    inv, pairs = inventory(Path(sys.argv[1]), Path(sys.argv[4]), args.mutate)
    if args.inventory:
        print(inv)
    else:
        if not (ROOT / "plan.md").read_text().endswith(inv + "\n"):
            raise ValueError("frozen inventory changed")
        measure(pairs, args.mutate)
