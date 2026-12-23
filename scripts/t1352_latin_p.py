#!/usr/bin/env python3
"""Diagnostic for the Latin p: a long null with own seed, and 200 draws on the reviewed seed 4.

Does not feed checks.csv.
"""
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE))
import t1352_recount as first_pass  # noqa: E402
import t1352_reviewed as reviewed  # noqa: E402

LONG = 5000


def count_at_or_above(paragraphs, draws, seed):
    later = first_pass.word_counts([w for p in paragraphs for line in p[1:] for w in line])
    real = reviewed.observed(paragraphs)
    rng = random.Random(seed)
    above = 0
    for _ in range(draws):
        drawn = [w for p in paragraphs for w in p[rng.randrange(1, len(p))]]
        counts = first_pass.word_counts(drawn)
        rest = later.copy()
        rest.subtract(counts)
        above += first_pass.js_matched(counts, rest) >= real
    return above


def main():
    latin = reviewed.latin(reviewed.REVIEWED)
    out = {}
    for label, draws, seed in (("own_seed_long", LONG, "1352:latin-long"),
                               ("reviewed_seed", reviewed.DRAWS, 4)):
        above = count_at_or_above(latin, draws, seed)
        out[label] = {"draws": draws, "at_or_above": above, "p": (1 + above) / (draws + 1)}
    Path(sys.argv[1]).write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
