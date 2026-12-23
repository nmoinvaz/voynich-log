"""Exploratory: the matched interval without draws (Poisson binomial), with two-glyph and two-letter minimums.
Usage: t1506_exact.py DL"""
import collections
import sys

from t1506_recount import FILES, JOINS
from t1506_reviewed import CLOSE, load, words


def exact(probs, q):
    dist = [1.0]
    for p in probs:
        dist = [a * (1 - p) + b * p for a, b in zip(dist + [0.0], [0.0] + dist)]
    total = 0.0
    for k, mass in enumerate(dist):
        total += mass
        if total >= q:
            return k / len(probs)


def main(dl):
    import t1506_reviewed as r
    glyph = r.GLYPH
    for minimum, pattern in (("glyphs", glyph), ("letters", r.re.compile("[a-z]"))):
        r.GLYPH = pattern
        for reading, name in FILES.items():
            pages, loci = load(f"{dl}/{name}")
            for join_name, kinds in JOINS.items():
                found = words(loci, kinds, True)[0]
                labels = [(p, g) for p, t, g in found if t == "L"]
                text = [(p, g) for p, t, g in found if t in "PRC"]
                by = {k: collections.defaultdict(list) for k in "IL"}
                for page, g in text:
                    for k in "IL":
                        by[k][pages.get(page, {}).get(k)].append(g[-1] in CLOSE)
                probs = []
                for page, _ in labels:
                    head = pages.get(page, {})
                    pool = by["I"].get(head.get("I"), [])
                    if len(pool) < 300:
                        pool = by["L"].get(head.get("L")) or [g[-1] in CLOSE for _, g in text]
                    probs.append(sum(pool) / len(pool))
                share = sum(g[-1] in CLOSE for _, g in labels) / len(labels)
                lo, hi = exact(probs, .005), exact(probs, .995)
                print(f"{minimum:7} {reading} {join_name:8} labels {len(labels):4} share {share:.4f} exact {lo:.4f}-{hi:.4f} "
                      f"{'replicates' if lo <= share <= hi else 'contradicts'}")


if __name__ == "__main__":
    main(*sys.argv[1:])
