"""Count pair power at 1.33x and the observed pairs for one text or all.

Usage: t1530_count.py DL OUT [--braces delete] [ID ...]
"""

import random
import sys
from fractions import Fraction
from functools import lru_cache
from math import comb, factorial
from pathlib import Path

import t1530_load as load

DRAWS = 20


@lru_cache(maxsize=None)
def arrangements(na, nb, no, after_a, before_b):
    """Arrangements of the middle lines by their number of a-over-b adjacencies."""
    m = na + nb + no
    if m == 0:
        return (0, 1) if after_a and before_b else (1,)
    chosen = []
    for j in range(min(na, nb) + 3):
        total = 0
        for left in range(2 if after_a else 1):
            for right in range(2 if before_b else 1):
                inner = j - left - right
                if inner < 0:
                    continue
                a, b = na - inner - right, nb - inner - left
                if a < 0 or b < 0:
                    continue
                total += factorial(inner + a + b + no) // (
                    factorial(inner) * factorial(a) * factorial(b) * factorial(no))
        chosen.append(total)
    exact = [sum((-1) ** (j - k) * comb(j, k) * chosen[j] for j in range(k, len(chosen)))
             for k in range(len(chosen))]
    while exact[-1] == 0:
        exact.pop()
    return tuple(exact)


def convolve(x, y):
    if len(x) < len(y):
        x, y = y, x
    out = [0.0] * (len(x) + len(y) - 1)
    for i, p in enumerate(y):
        if p:
            out[i:i + len(x)] = [o + p * q for o, q in zip(out[i:], x)]
    while len(out) > 1 and out[-1] < 1e-300:
        out.pop()
    return out


class Block:
    def __init__(self, lines):
        self.lines = lines
        n = len(lines)
        self.middle = lines[2:n - 1] if n > 3 else []
        self.fixed = list(zip(lines, lines[1:]))
        if self.middle:
            self.fixed = [(lines[0], lines[1])]
            self.counts = {c: self.middle.count(c) for c in set(self.middle)}
            self.left, self.right = lines[1], lines[-1]

    def key(self, a, b):
        na, nb = self.counts.get(a, 0), self.counts.get(b, 0)
        return na, nb, len(self.middle) - na - nb, self.left == a, self.right == b

    def mean(self, a, b):
        total = Fraction(sum(1 for pair in self.fixed if pair == (a, b)))
        if not self.middle:
            return total
        m = len(self.middle)
        na, nb = self.counts.get(a, 0), self.counts.get(b, 0)
        total += Fraction((self.left == a) * nb + na * (self.right == b), m)
        if m > 1:
            total += Fraction((m - 1) * na * nb, m * (m - 1))
        return total


class Pair:
    def __init__(self, blocks, a, b):
        self.a, self.b = a, b
        self.mean = sum((block.mean(a, b) for block in blocks), Fraction(0))
        self.offset = sum(block.fixed.count((a, b)) for block in blocks)
        self.parts = []
        for i, block in enumerate(blocks):
            if block.middle:
                ways = arrangements(*block.key(a, b))
                total = sum(ways)
                if len(ways) > 1:
                    low = next(k for k, w in enumerate(ways) if w)
                    self.offset += low
                    if len(ways) - low > 1:
                        self.parts.append((i, low, [w / total for w in ways[low:]]))
        pmf = [1.0]
        for _, _, p in self.parts:
            pmf = convolve(pmf, p)
        self.pmf = pmf
        self.maximum = self.offset + sum(len(p) - 1 for _, _, p in self.parts)
        lower, upper = [], [0.0] * (len(pmf) + 1)
        running = 0.0
        for p in pmf:
            running += p
            lower.append(running)
        for i in range(len(pmf) - 1, -1, -1):
            upper[i] = upper[i + 1] + pmf[i]
        self.lower, self.upper = lower, upper

    def p(self, count):
        k = count - self.offset
        low = self.lower[min(k, len(self.lower) - 1)] if k >= 0 else 0.0
        high = self.upper[max(k, 0)] if k < len(self.pmf) else 0.0
        return min(1.0, 2 * min(low, high))


def bh(ps, level=0.05):
    ordered = sorted(ps)
    cut = -1.0
    for rank, p in enumerate(ordered, 1):
        if p <= level * rank / len(ps):
            cut = p
    return cut


def adjusted(ps):
    order = sorted(range(len(ps)), key=ps.__getitem__)
    out, running = [0.0] * len(ps), 1.0
    for rank in range(len(ps), 0, -1):
        i = order[rank - 1]
        running = min(running, ps[i] * len(ps) / rank)
        out[i] = running
    return out


def choose(weights, rng):
    point = rng.random() * sum(weights)
    for i, w in enumerate(weights):
        point -= w
        if point < 0:
            return i
    return max(i for i, w in enumerate(weights) if w)


class Sampler:
    """Shuffle every block, uniformly among texts with a fixed count of one pair."""

    def __init__(self, blocks, pair):
        self.blocks, self.pair = blocks, pair
        suffix = [[1.0]]
        for _, _, p in reversed(pair.parts):
            suffix.append(convolve(suffix[-1], p))
        self.suffix = suffix[::-1]

    def draw(self, target, rng):
        pair = self.pair
        remaining = target - pair.offset
        wanted = {}
        for n, (i, low, p) in enumerate(pair.parts):
            rest = self.suffix[n + 1]
            weights = [q * rest[remaining - k] if 0 <= remaining - k < len(rest) else 0.0
                       for k, q in enumerate(p)]
            k = choose(weights, rng)
            wanted[i] = low + k
            remaining -= k
        assert remaining == 0
        out = []
        for i, block in enumerate(self.blocks):
            if not block.middle:
                out.append(block.lines)
                continue
            ways = arrangements(*block.key(pair.a, pair.b))
            need = wanted.get(i, next(k for k, w in enumerate(ways) if w))
            out.append(block.lines[:2] + self.arrange(block, need, rng) + block.lines[-1:])
        return out

    def arrange(self, block, need, rng):
        a, b = self.pair.a, self.pair.b
        others = [c for c in block.middle if c != a and c != b]
        rng.shuffle(others)
        left = [block.counts.get(a, 0), block.counts.get(b, 0), len(others)]
        previous = block.left == a
        shape = []
        for _ in block.middle:
            weights = []
            for kind in range(3):
                weight = 0
                if left[kind]:
                    rest = list(left)
                    rest[kind] -= 1
                    k = need - (previous and kind == 1)
                    ways = arrangements(*rest, kind == 0, block.right == b)
                    if 0 <= k < len(ways):
                        weight = ways[k]
                weights.append(weight)
            point = rng.randrange(sum(weights))
            kind = 0
            while point >= weights[kind]:
                point -= weights[kind]
                kind += 1
            need -= previous and kind == 1
            left[kind] -= 1
            previous = kind == 0
            shape.append(kind)
        fill = iter(others)
        return [a if k == 0 else b if k == 1 else next(fill) for k in shape]


def counts(texts, index):
    seen = {}
    for lines in texts:
        for key in zip(lines, lines[1:]):
            seen[key] = seen.get(key, 0) + 1
    return [seen.get(key, 0) for key in index]


def run(name, lines, classes):
    blocks = [Block(x) for x in lines]
    pairs = []
    for a in classes:
        for b in classes:
            if a != b:
                mean = sum((block.mean(a, b) for block in blocks), Fraction(0))
                if mean >= 5:
                    pairs.append(Pair(blocks, a, b))
    index = [(p.a, p.b) for p in pairs]
    observed = counts(lines, index)
    raw = [p.p(o) for p, o in zip(pairs, observed)]
    cut, fdr = bh(raw), adjusted(raw)
    rng = random.Random(658)
    rows = []
    for i, pair in enumerate(pairs):
        exact = pair.mean * Fraction(133, 100)
        target = int(exact + Fraction(1, 2))
        feasible = target <= pair.maximum
        p_target = pair.p(target) if feasible else None
        hits = 0
        if feasible and p_target <= 0.05:
            sampler = Sampler(blocks, pair)
            for _ in range(DRAWS):
                seen = counts(sampler.draw(target, rng), index)
                assert seen[i] == target
                ps = [q.p(c) for q, c in zip(pairs, seen)]
                hits += ps[i] <= bh(ps) and target > pair.mean
        show = {"X": "other"}
        rows.append((
            show.get(pair.a, pair.a), show.get(pair.b, pair.b), f"{float(pair.mean):.6f}",
            target, pair.maximum, f"{p_target:.9g}" if feasible else "-", hits,
            observed[i], f"{observed[i] / float(pair.mean):.4f}", f"{raw[i]:.8g}",
            f"{fdr[i]:.8g}",
            ("excess" if observed[i] > pair.mean else "deficit") if raw[i] <= cut else "no",
            "yes" if observed[i] >= exact else "no"))
    return rows


HEADER = ("above below mean target maximum p_target detections observed ratio raw_p bh_p call "
          "at_133").split()


def main(argv):
    dl, out = argv[0], Path(argv[1])
    rest = argv[2:]
    delete = rest[:2] == ["--braces", "delete"]
    wanted = rest[2:] if delete else rest
    wanted = wanted or load.IDS + ["ZL3b"]
    out.mkdir(parents=True, exist_ok=True)
    books = load.manuscripts(dl) if set(wanted) - {"ZL3b"} else {}
    for name in wanted:
        if name == "ZL3b":
            lines, classes = load.zl_blocks(dl, delete), load.ZL_CLASSES
        else:
            lines, top = load.classed(books[name][0])
            classes = top
        rows = run(name, lines, classes)
        text = "\t".join(HEADER) + "\n"
        text += "".join("\t".join(map(str, row)) + "\n" for row in rows)
        (out / f"{name}.tsv").write_text(text, encoding="utf-8")
        feasible = sum(r[5] != "-" for r in rows)
        line = (f"{name} blocks={len(lines)} lines={sum(map(len, lines))} eligible={len(rows)} "
                f"feasible={feasible} p05={sum(r[5] != '-' and float(r[5]) <= .05 for r in rows)} "
                f"powered={sum(r[6] >= 16 for r in rows)} "
                f"excess={sum(r[11] == 'excess' for r in rows)} "
                f"at133={sum(r[12] == 'yes' for r in rows)} "
                f"at133_powered={sum(r[12] == 'yes' and r[6] >= 16 for r in rows)}")
        print(line, flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
