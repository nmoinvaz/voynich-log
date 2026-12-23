"""Independently simulate the three statistical calibration designs."""
from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import sqrt
from pathlib import Path
from random import Random
from statistics import pstdev
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t1285_units import sources, TARGETS

PAIRS = (("y", "o"), ("y", "d"), ("o", "q"), ("d", "q"), ("s", "q"), ("q", "ch"), ("q", "sh"))
WANTED = set(PAIRS)
N = 10000
TRIALS = 200


def expectation(pages):
    terms = [Fraction() for _ in PAIRS]
    for rows in pages.values():
        upper, lower = map(Counter, zip(*rows))
        for i, (a, b) in enumerate(PAIRS):
            terms[i] += Fraction(upper[a]*lower[b], len(rows))
    return sum(terms)


def units(dl):
    margins, reference, extra = sources(dl)
    weights = {k: float(expectation({k: v})) for k, v in margins.items()}
    for i, target in enumerate(TARGETS):
        order = sorted(margins)
        Random(739+i).shuffle(order)
        selected = {}
        have = 0
        for page in order:
            new = have + weights[page]
            if have and new > 1.15*target:
                continue
            selected[page] = margins[page]
            have = new
            if have >= .95*target:
                break
        yield 17+i, 839+i, f"openers E~{target}", selected
    yield 59, 939, "ZL3b all 452 post-stem pairs", reference
    for i, (label, group) in enumerate(extra):
        yield 65+i, 1039+i, label, group


def swaps(matrix, order):
    choices = [[], []]
    scores = [row[col] for row, col in zip(matrix, order)]
    for i, j in combinations(range(len(order)), 2):
        delta = matrix[i][order[j]] + matrix[j][order[i]] - scores[i] - scores[j]
        if delta > 0:
            choices[delta-1].append((i, j))
    return choices


def reach(matrices, order, start, goal, rng):
    if start >= goal:
        return start
    work = [row.copy() for row in order]
    options = [swaps(m, row) for m, row in zip(matrices, work)]
    score = start
    while score < goal:
        double = score + 2 <= goal
        weights = [len(a) + double*len(b) for a, b in options]
        if not sum(weights):
            break
        rank = rng.randrange(sum(weights))
        for k, w in enumerate(weights):
            if rank < w:
                break
            rank -= w
        a, b = options[k]
        i, j = a[rank] if rank < len(a) else b[rank-len(a)]
        row = work[k]
        row[i], row[j] = row[j], row[i]
        score += 1 + (rank >= len(a))
        options[k] = swaps(matrices[k], row)
    return score


def cutoffs(draws):
    freq = Counter(draws)
    above = len(draws)
    for x in range(max(freq)+2):
        if 20*(above+1) < len(draws)+1:
            fixed = x
            break
        above -= freq[x]
    mid = next(x for x in range(fixed+1) if
               10*(freq[x]+2*sum(c for v, c in freq.items() if v > x)) < len(draws))
    return fixed, mid


def simulate(group, seed):
    rng = Random(seed)
    mats = []
    for key in sorted(group):
        a, b = zip(*group[key])
        mats.append([bytes((x, y) in WANTED for y in b) for x in a])
    indices = [list(range(len(m))) for m in mats]
    n = sum(map(len, indices))
    exact = expectation(group)
    e = float(exact)
    goal = int(1.37*e+.5)

    def exchange(keep=False):
        score = 0
        arrangement = []
        for m, positions in zip(mats, indices):
            shuffled = positions.copy()
            rng.shuffle(shuffled)
            score += sum(row[j] for row, j in zip(m, shuffled))
            if keep:
                arrangement.append(shuffled)
        return (score, arrangement) if keep else score

    null = [exchange() for _ in range(N)]
    fixed, mid = cutoffs(null)
    control = [exchange() for _ in range(N)]
    sd = pstdev(null)
    mean = sum(null)/N
    fourth = sum((v-mean)**4 for v in null)/N
    result = dict(pairs=n, pages=len(group), exact=str(exact), E=e, goal=goal,
                  cut=fixed, midcut=mid, null_sd=sd,
                  sd_se=sqrt(max(0, fourth-sd**4)/N)/(2*sd) if sd else 0)
    goals, achieved = [], []
    for _ in range(TRIALS):
        start, draw = exchange(True)
        f = reach(mats, draw, start, goal, rng)
        bgoal = sum(rng.random() < 1.37*e/n for _ in range(n))
        b = reach(mats, draw, start, bgoal, rng)
        goals.append(bgoal)
        achieved.append((f, b))
    for design, threshold in (("fixed", fixed), ("binomial", fixed), ("midp", mid)):
        vals = [v[design == "binomial"] for v in achieved]
        targets = goals if design == "binomial" else [goal]*TRIALS
        result[design] = dict(detect=sum(v >= max(g, threshold) for g, v in zip(targets, vals)),
                              completed=sum(v >= g for g, v in zip(targets, vals)),
                              fp200=sum(v >= threshold for v in control[:TRIALS]),
                              size=sum(v >= threshold for v in control)/N,
                              mean_planted=sum(vals)/TRIALS, mean_se=pstdev(vals)/sqrt(TRIALS-1))
    return result


if __name__ == "__main__":
    dl, dest = map(Path, sys.argv[1:])
    dest.mkdir(parents=True, exist_ok=False)
    for line, seed, label, pages in units(dl):
        row = dict(line=line, seed=seed, label=label, subset=sorted(pages), **simulate(pages, seed))
        (dest / f"{line}.json").write_text(json.dumps(row, indent=2)+"\n")
        print(line, label, row["pairs"], round(row["E"], 2), row["binomial"]["detect"], flush=True)
