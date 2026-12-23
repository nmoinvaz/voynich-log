"""Recount of the opening glyphs of adjacent lines in IT2a and ZL3b."""

import argparse
import itertools
import json
import math
import random
import re
import sys
from collections import Counter
from pathlib import Path

GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|.")
GALLOWS = frozenset("k t p f cth ckh cph cfh".split())
PAIRS = {
    "A": "o>q q>ch y>o k>d d>t t>o d>q d>sh y>d t>y",
    "B": "d>q q>ch p>o q>sh o>q y>d s>p p>d p>y s>q",
}
SOURCES = {"ZL3b": "ZL3b-n.txt", "IT2a": "IT2a-n.txt"}
PAGE = re.compile(r"^<(f[0-9A-Za-z]+)>\s*(<!.*>)?")
LOCUS = re.compile(r"^<(f[0-9A-Za-z]+)\.[^,>]+,.(.)[^>]*>\s*(.*)$")


def opening(text):
    text = re.sub(r"<![^>]*>", "", text)
    text = re.sub(r"<[^>]*>", ".", text)
    text = re.sub(r"\[([^:\]]*)[^\]]*\]", r"\1", text)
    text = re.sub(r"@\d+;?", "?", text)
    text = re.sub(r"[{}']", "", text).lower()
    tokens = [t for t in re.split(r"[.,\s]+", text) if t]
    return GLYPH.match(tokens[0]).group() if tokens else None


def read_pages(path):
    """Return {section: [page lines]}, each line a (glyph, noninitial) pair."""
    sections = {"A": [], "B": []}
    section, lines = None, None
    for raw in path.read_text(encoding="latin-1").splitlines():
        page = PAGE.match(raw)
        if page:
            language = re.search(r"\$L=(\w)", page.group(2) or "")
            section = language.group(1) if language else None
            lines = []
            if section in sections:
                sections[section].append(lines)
            continue
        locus = LOCUS.match(raw)
        if not locus or locus.group(2) != "P" or section not in sections:
            continue
        glyph = opening(locus.group(3))
        if glyph is not None:
            lines.append((glyph, "<%>" not in locus.group(3)))
    return sections


def measured(pages, noninitial=True):
    return [(a[0], b[0]) for lines in pages for a, b in zip(lines, lines[1:])
            if b[1] is noninitial]


def expected(pages, above, below, noninitial=True, exclude_self=True):
    total = 0.0
    for lines in pages:
        lower = [line for line in lines if line[1] is noninitial]
        n_above = sum(line[0] in above for line in lines)
        n_below = sum(line[0] in below for line in lower)
        both = sum(line[0] in above and line[0] in below for line in lower) if exclude_self else 0
        if lines:
            total += (n_above * n_below - both) / len(lines)
    return total


def enumeration_check():
    lines = [("k", False), ("k", True), ("o", True), ("t", False), ("k", True), ("o", True)]
    worst = {True: 0.0, False: 0.0}
    for noninitial in (True, False):
        for above, below in itertools.product(("k", "o", "t", "kt"), repeat=2):
            orders = list(itertools.permutations(lines))
            count = sum(a in above and b in below
                        for order in orders for a, b in measured([order], noninitial))
            for exclude in (True, False):
                value = expected([lines], above, below, noninitial, exclude)
                worst[exclude] = max(worst[exclude], abs(value - count / len(orders)))
    return {"with_self_exclusion": worst[True] < 1e-12, "mutant_fails": worst[False] > 1e-3}


def mutual_information(joint):
    total = sum(joint.values())
    above, below = Counter(), Counter()
    for (a, b), n in joint.items():
        above[a] += n
        below[b] += n
    return sum(n * math.log2(n * total / (above[a] * below[b]))
               for (a, b), n in joint.items()) / total


def unequal_mi(pages):
    return mutual_information(Counter(p for p in measured(pages) if p[0] != p[1]))


def null_draws(pages, draws, seed):
    rng = random.Random(seed)
    shuffled = [list(lines) for lines in pages]
    values = []
    for _ in range(draws):
        for lines in shuffled:
            rng.shuffle(lines)
        values.append(unequal_mi(shuffled))
    return values


def mean_sd(values):
    mean = sum(values) / len(values)
    return mean, math.sqrt(sum((v - mean) ** 2 for v in values) / len(values))


def jackknife(observed, values):
    """Delete-one standard errors of the null mean and of z."""
    n = len(values)
    mean, sd = mean_sd(values)
    total, squares = n * mean, sum((v - mean) ** 2 for v in values)
    zs, means = [], []
    for v in values:
        m = (total - v) / (n - 1)
        s2 = (squares - (v - mean) ** 2 * n / (n - 1)) / (n - 1)
        means.append(m)
        zs.append((observed - m) / math.sqrt(s2))
    return [math.sqrt(n - 1) * mean_sd(x)[1] for x in (means, zs)]


def count(pages, pairs, draws, seed):
    inside = measured(pages)
    observed = unequal_mi(pages)
    values = null_draws(pages, draws, seed)
    mean, sd = mean_sd(values)
    se_mean, se_z = jackknife(observed, values)
    result = {
        "pages": len(pages), "lines": sum(map(len, pages)),
        "all": len(inside), "unequal": sum(a != b for a, b in inside),
        "mi": observed, "null_mi": mean, "null_sd": sd, "z": (observed - mean) / sd,
        "se_null_mi": se_mean, "se_z": se_z,
    }
    for name, noninitial in (("inside", True), ("across", False)):
        seen = sum(a in GALLOWS and b in GALLOWS for a, b in measured(pages, noninitial))
        want = expected(pages, GALLOWS, GALLOWS, noninitial)
        result[name] = {"observed": seen, "expected": want, "ratio": seen / want}
    tally = Counter(inside)
    directed = []
    for pair in pairs.split():
        a, b = pair.split(">")
        forward = expected(pages, {a}, {b})
        directed.append({"above": a, "below": b, "observed": tally[a, b], "expected": forward,
                         "ratio": tally[a, b] / forward,
                         "reverse": tally[b, a] / expected(pages, {b}, {a})})
    result["directed"] = directed
    result["above_1.3"] = sum(d["ratio"] > 1.3 for d in directed)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path, help="folder with the IVTFF files")
    parser.add_argument("out", type=Path, help="output .json")
    parser.add_argument("--draws", type=int, default=2000)
    parser.add_argument("--seed", type=int, default=586)
    args = parser.parse_args()
    report = {"draws": args.draws, "seed": args.seed, "enumeration": enumeration_check()}
    if not all(report["enumeration"].values()):
        sys.exit(f"enumeration check failed: {report['enumeration']}")
    for source, name in SOURCES.items():
        sections = read_pages(args.data / name)
        report[source] = {s: count(sections[s], PAIRS[s], args.draws, args.seed) for s in PAIRS}
    args.out.write_text(json.dumps(report, indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
