"""Freeze the thinned samples and test their sensitivity on synthetic orders."""
from collections import Counter
from fractions import Fraction
from itertools import permutations
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from t849_calibrate import NAMES, ROOT, base, frozen, read, require, table

OUT = ROOT / "t850"
ARMS = ("independent", "one_step", "slow")


def save(name, header, rows):
    data = table(header, rows)
    path = OUT / (name + ".csv")
    if "--verify" in sys.argv:
        require(path.read_bytes() == data, "replay " + name)
    else:
        path.write_bytes(data)


def rng(name, arm, trial, purpose):
    return np.random.default_rng([850, NAMES.index(name), arm, trial, purpose])


def indices(n, parity):
    return range(parity, n, 2)


def thin(parts, parity):
    rows = []
    for sec, page, first, last, v in parts:
        use = list(indices(len(v), parity))
        if len(use) < 4:
            continue
        require(all(b-a == 2 for a,b in zip(use,use[1:])), "adjacent lines")
        rows.append((sec, page, first, last, [v[i] for i in use]))
    return rows


def inventory(groups):
    rows = []
    for name in NAMES:
        for parity in (0, 1):
            for _, page, first, last, v in groups[name, "clear"]:
                keep = list(indices(len(v), parity))
                positions = " ".join(str(i+1) for i in keep)
                rows.append([name, parity, page, first, last, len(v), positions, int(len(keep)>=4)])
    return table("reading parity page first last full interior_positions eligible", rows)


def test(parts, count, random):
    observed = base.observed(parts)
    expected = base.expectation(parts) * base.edges(parts)
    null = base.exchanges(parts, count, random)["pooled"]
    p = base.lower(null, observed)
    reduction = 1-observed/expected if expected else Fraction()
    call = p <= .05 and reduction >= Fraction(1,10)
    return observed, expected, null, p, reduction, call


def synthetic(parts, arm, random):
    ordered = []
    for sec, page, first, last, v in parts:
        require(v == sorted(v), "unsorted gate inputs")
        n = len(v)
        if len(indices(n, 0)) < 4:
            continue
        if arm == "one_step":
            noise = random.standard_normal(n+1)
            scores = noise[:-1] + noise[1:]
        else:
            scores = random.standard_normal(n)
            if arm == "slow":
                sign = 2*int(random.integers(2))-1
                scores += 3*sign*np.arange(n)/(n-1)
        values = np.asarray(v)[np.argsort(np.argsort(scores))].tolist()
        ordered.append((sec, page, first, last, values))
    return thin(ordered, 0)


def fixture():
    toy = [("A","p",1,9,[1,10,1,20,4,30,8]),
           ("A","p",10,19,[3,10,3,20,3,30,3,40]),
           ("A","q",1,8,[1,2,3,4,5,6])]
    a = thin(toy, int("--mutate=parity" in sys.argv))
    b = thin(toy, 1)
    require([r[-1] for r in a] == [[1,1,4,8], [3]*4] and
            [r[-1] for r in b] == [[10,20,30,40]], "off by one")
    require(base.edges(a)==6 and base.observed(a)==7, "crossed a break")
    counts = Counter()
    for order in permutations(a[0][-1]):
        value = int(base.total(order))
        require(value == base.total(order[::-1]), "reversal")
        counts[value] += 1
    mean = Fraction(sum(k*v for k,v in counts.items()), sum(counts.values()))
    require(mean == base.contribution(a[0][-1]), "exact expectation")
    save("toy", "sum orders expected_sum", [[k,v,str(mean)] for k,v in sorted(counts.items())])


def gate():
    fixture()
    groups = frozen()
    manifest = inventory(groups)
    path = OUT / "samples.csv"
    if "--verify" in sys.argv:
        require(path.read_bytes() == manifest, "sample replay")
    else:
        path.write_bytes(manifest)
    trials, summary = [], []
    for name in NAMES:
        full = groups[name, "clear"]
        size = thin(full, 0)
        calls = []
        for i, arm in enumerate(ARMS):
            hits = 0
            for trial in range(1, 101):
                sample = synthetic(full, arm, rng(name, i, trial, 0))
                obs, exp, _, p, reduction, hit = test(sample, 999, rng(name, i, trial, 1))
                trials.append([name, arm, trial, obs, str(exp), f"{p:.3f}",
                               f"{float(reduction):.8f}", int(hit)])
                hits += int(hit)
            calls.append(hits)
        passed = max(calls[:2]) <= 10 and calls[2] >= 80
        summary.append([name, len(size), base.edges(size), *calls, "pass" if passed else "untestable"])
        print(summary[-1], flush=True)
    save("trials", "reading arm trial sum expected_sum p R hit", trials)
    save("gate", "reading paragraphs pairs independent one_step slow status", summary)
    require(all(r[-1] == "pass" for r in summary), "untestable")


if __name__ == "__main__":
    gate()
