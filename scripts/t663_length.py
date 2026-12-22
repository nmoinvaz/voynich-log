"""Standardized end-word contrasts, with a control gate before observed positions."""
from collections import defaultdict
from math import isclose, sqrt
from pathlib import Path
from random import Random
from statistics import fmean, pstdev, pvariance
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t663_lines as lines
from t636_roles import table, row


def d(lengths, sd, i=-1):
    k = lengths[i]
    return (k - (sum(lengths)-k)/(len(lengths)-1))/sd


def page_ci(pages, values):
    ids = {}
    group = [ids.setdefault(p, len(ids)) for p in pages]
    totals = np.bincount(group, weights=values)
    counts = np.bincount(group)
    take = np.random.default_rng(663).integers(len(ids), size=(2000, len(ids)))
    means = totals[take].sum(axis=1)/counts[take].sum(axis=1)
    return fmean(values), *np.percentile(means, [2.5, 97.5])


def noise(rows, sd):
    return sqrt(sum(pvariance(w)*(len(w)/(len(w)-1))**2 for w in rows))/len(rows)/sd


def plant(rows, rng, sd, mutation):
    step = max(1, round(sd))
    donors = defaultdict(list)
    for words in rows:
        for n in words:
            donors[n].append(n)
    possible = [i for i, w in enumerate(rows) if w[-1]-step in donors]
    size = (3*len(rows)+5)//10
    if len(possible) < size:
        return None
    planted = list(rows)
    for i in rng.sample(possible, size):
        w = rows[i]
        if mutation != "plant":
            planted[i] = [*w[:-1], rng.choice(donors[w[-1]-step])]
    return planted


def fixture(mutation):
    words = [1, 2, 3, 6]
    if d(words, 2, 0 if mutation == "edge" else -1) != 2 or d(words, 2, 0) != -4/3:
        raise ValueError("word contrast fixture failed")
    if not isclose(noise([words], 2), pstdev(d(words, 2, i) for i in range(4))):
        raise ValueError("shuffle variance fixture failed")
    data = [("t", ["aa", "a", "a", "he"]), ("t", ["llo", "b", "c", "d", "e"])]
    test, last, c = lines.collect([("p", data, {"hello": 2, "llo": 1})], True, mutation == "split")
    if test or c["split"] != 1 or last[0][1] != (1, 1, 1, 1):
        raise ValueError("outgoing split fixture failed")
    if lines.glyphs("chshckhcthcphcfh") != ["ch", "sh", "ckh", "cth", "cph", "cfh"]:
        raise ValueError("EVA glyph fixture failed")
    pages = ["a", "a", "b"] if mutation != "page" else ["a", "a", "a"]
    if page_ci(pages, [0, 0, 3]) != (1., 0., 3.):
        raise ValueError("bootstrap page fixture failed")
    toy = [[1, 3, 4, 5]]*100
    planted = plant(toy, Random(1663), 2, mutation)
    if not isclose(fmean(d(w, 2) for w in toy)-fmean(d(w, 2) for w in planted), .3):
        raise ValueError("planted shortening fixture failed")


def controls(key, sample, sd, mutation):
    rng, injections = Random(663), Random(1663)
    pages = [r[0] for r in sample]
    rows = [sorted(r[1]) for r in sample]
    check = key in ("B3", "D3", "H1") or "-" in key
    null, drops, margins = [], [], []
    for _ in range(20):
        shuffled = [w.copy() for w in rows]
        for w in shuffled:
            rng.shuffle(w)
        before = fmean(d(w, sd) for w in shuffled)
        null.append(before)
        if check:
            planted = plant(shuffled, injections, sd, mutation)
            if planted is not None:
                center, _, high = page_ci(pages, [d(w, sd) for w in planted])
                drops.append(before-center)
                margins.append(before-high)
    hits = sum(abs(x) < .02 for x in null)
    kept = sum(x >= .2 and margin > 0 for x, margin in zip(drops, margins))
    stats = (key, len(set(pages)), len(rows), f"{sd:.5f}", f"{noise(rows, sd):.5f}",
             f"{min(null):+.5f}", f"{max(null):+.5f}", hits)
    planted = None
    if check:
        planted = (key, max(1, round(sd)), len(drops), f"{min(drops, default=0):.5f}",
                   f"{min(margins, default=0):.5f}", kept)
    return stats, planted


def measure(data):
    table("Observed contrasts", "Text Sample Lines Mean Low High")
    results = {}
    for key, (main, last, sd) in data.items():
        groups = [("Main", main, -1), ("First", [r for r in main if r[2]], 0), ("Final", last, -1)]
        if "-" in key:
            groups.append(("No-m", [r for r in main if not r[3]], -1))
        for label, sample, pos in groups:
            if not sample:
                row(key, label, 0, "—", "—", "—")
                continue
            values = [d(r[1], sd, pos) for r in sample]
            avg, lo, hi = page_ci([r[0] for r in sample], values)
            row(key, label, len(sample), f"{avg:+.5f}", f"{lo:+.5f}", f"{hi:+.5f}")
            if label == "Main":
                results[key] = avg, lo, hi
    panel = [v for k, v in results.items() if "-" not in k]
    floor, low, _ = min(panel)
    ceiling = max(panel)[0]
    zl = [results["ZL3b-"+lg] for lg in "AB"]
    if all(avg < floor and hi < low for avg, _, hi in zl):
        print("\nUnusual.")
    elif all(floor <= avg <= ceiling for avg, _, _ in zl):
        print("\nOrdinary.")
    else:
        print("\nBetween.")


def main(repo, dl, mutation):
    fixture(mutation)
    print("# T663 · Word lengths at the margin")
    data, checks = {}, []
    table("Consecutive exclusions and samples", "Text Physical No-last Split Unknown Short Final Main")
    for key, sample, last, c in lines.texts(repo, dl, mutation):
        if sum(c[k] for k in ("empty", "split", "unknown", "short")) + len(last) + len(sample) != c["all"]:
            raise ValueError("line counts do not reconcile")
        row(key, c["all"], c["empty"], c["split"], c["unknown"], c["short"], len(last), len(sample))
        sd = pstdev(x for r in sample for x in r[1])
        data[key] = sample, last, sd
        checks.append(controls(key, sample, sd, mutation))
    table("Within-line shuffle controls", "Text Pages Lines Word-SD Null-SD Minimum Maximum Passes")
    for stats, _ in checks:
        row(*stats)
    table("Shortening plants", "Text Units Feasible Min-drop Min-clearance Passes")
    for _, planted in checks:
        if planted:
            row(*planted)
    failed = sum(s[-1] < 18 for s, _ in checks)
    bad = sum(p[-1] != 20 for _, p in checks if p)
    if failed or bad:
        print(f"\nStopped before observed D. Shuffle controls failed for {failed} texts and plants failed for {bad}.")
        raise SystemExit("word-length controls failed")
    measure(data)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[4]),
         next((x.split("=")[1] for x in sys.argv if x.startswith("--mutate=")), ""))
