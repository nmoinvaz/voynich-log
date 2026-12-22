"""Measure interior length slopes on continuing lines inside text blocks."""
import argparse
from collections import Counter
from itertools import chain, permutations
from operator import mul
from functools import lru_cache
from math import isclose, sqrt
from pathlib import Path
from random import Random
from statistics import fmean, pstdev, pvariance
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t667_length as prior
from t667_length import old, row, table

lines = old.lines
PLANTS = {"ZL3b-B", "B3", "D3", "H1"}


def annotate(blocks, manuscript):
    """Reconstruct paragraph role and opener alongside the earlier inventory."""
    for page, block, vocab in blocks:
        roles = [lines.boundary(block, i, vocab) for i in range(len(block))]
        for i, (s, words, *marks) in enumerate(block[:-1]):
            start, split = roles[i]
            if split:
                words = words[1:]
            after = block[i+1][1]
            if (not words or not words[-1] or any(roles[i+1]) or not after or not after[0]
                    or (marks[-1] if marks else s.endswith(lines.MARKS))):
                continue
            sizes = tuple(len(w) if manuscript else len(lines.glyphs(w)) for w in words if w)
            if len(sizes) >= 4:
                record = page, sizes, bool(words[0]), words[-1].endswith("m")
                yield record, start


def select(records, mutation):
    readable = [(r, first) for r, first in records if r[2] or mutation == "unreadable"]
    later = [(r[0], r[1]) for r, first in readable if not first or mutation == "start"]
    main = [(p, w) for p, w in later if len(w) >= (5 if mutation == "short" else 6)]
    return len(readable), len(later), main


def samples(repo, dl, mutation):
    selected = lines.frozen(dl, mutation)
    for key, blocks in chain(lines.manuscripts(dl, selected), lines.voynich(repo, dl)):
        manuscript = key in selected
        main, last, c = lines.collect(blocks, manuscript)
        if manuscript and tuple(c[k] for k in ("all", "first", "later", "marked", "guessed")) != selected[key]:
            raise ValueError(f"T652 inventory mismatch for {key}")
        info = key, c["all"], c["empty"], c["split"], c["unknown"], c["short"], len(last), len(main)
        prior.check_old(info)
        row(*info)
        annotated = list(annotate(blocks, manuscript))
        if [r for r, _ in annotated] != main:
            raise ValueError(f"T667 records mismatch for {key}")
        yield key, (len(main), *select(annotated, mutation))


@lru_cache(None)
def weights(n):
    return tuple(2*i-n+1 for i in range(n))


def slope(words, sd, part="all"):
    n = len(words)
    if part != "all":
        size = 1 + (n-1)//3
        words = words[:size] if part == "first" else words[-size:]
    k = len(words)
    # The subset keeps the spacing of the full interior.
    return 6*(n-1)*sum(map(mul, weights(k), words))/(k*(k*k-1)*sd)


def exact(rows, sd, mutation):
    total, alternate = 0., 0.
    for w in rows:
        n = len(w)
        sxx = sum((i/(n-1)-.5)**2 for i in range(n))
        total += n*pvariance(w)/((n-1)*sxx)
        alternate += 12*(n*sum(x*x for x in w)-sum(w)**2)/(n*n*(n+1))
    if mutation == "noise":
        total *= 2
    if not isclose(total, alternate, rel_tol=1e-11):
        raise ValueError("slope variance mismatch")
    return sqrt(total)/len(rows)/sd


def plant(w, sd, mutation):
    step = (.2 if mutation == "sign" else -.2)*sd
    return [v+step*(i/(len(w)-1)-.5) for i, v in enumerate(w)]


def decision(low, high, floor):
    if high < min(0., floor):
        return "crowding gradient"
    return "flat" if low <= 0 <= high else "between"


def fixtures(mutation):
    prior.fixtures(mutation)
    block = [("", ["a"]*6), ("", ["a"]*5), ("", ["a"]*6),
             ("", [None]+["a"]*6), ("", ["ch"]*6), ("", ["a"]*6)]
    data = [("p", block, Counter(a=2, ch=2))]
    selected = select(list(annotate(data, False)), mutation)
    if selected != (3, 2, [("p", (1,)*6)]):
        raise ValueError("line selection failed")
    trend = [5, 4, 3, 2, 1]
    if any(slope(trend, 2, part) != -2 for part in ("all", "first", "last")):
        raise ValueError("linear trend failed")
    bent = [3, 1, 1, 4]
    if (slope(bent, 1, "last" if mutation == "third" else "first") != -6
            or slope(bent, 1, "last") != 9):
        raise ValueError("local slope failed")
    if not isclose(pstdev(slope(w, 2) for w in permutations(bent)), exact([bent], 2, mutation)):
        raise ValueError("permutation variance failed")
    if not isclose(slope(plant(bent, 2, mutation), 2)-slope(bent, 2), -.2):
        raise ValueError("planted slope failed")
    if (decision(-1., 0., -.5) != "flat" or decision(-1., -.6, -.5) != "crowding gradient"
            or decision(-1., -.6 if mutation == "touch" else -.5, -.5) != "between"):
        raise ValueError("decision boundary failed")


def calibrate(key, words, sd, mutation):
    pages = [p for p, _ in words]
    rows = [sorted(w[1:-1]) for _, w in words]
    sigma = exact(rows, sd, mutation)
    rng = Random(663)
    z, estimates, upper = [], [], []
    for trial in range(prior.N):
        shuffled = [w.copy() for w in rows]
        for w in shuffled:
            rng.shuffle(w)
        before = fmean(slope(w, sd) for w in shuffled)
        z.append(before/sigma)
        if trial < 20 and key in PLANTS:
            values = [slope(plant(w, sd, mutation), sd) for w in shuffled]
            avg, _, high = old.page_ci(pages, values)
            if not isclose(avg-before, -.2, abs_tol=1e-12):
                raise ValueError("planted shift mismatch")
            estimates.append(avg)
            upper.append(high)
    check = None
    if upper:
        check = (key, len(upper), f"{min(estimates):+.6f}", f"{max(estimates):+.6f}",
                 f"{max(upper):+.6f}", sum(v < 0 for v in upper))
    return sigma, z, check


def screen(repo, dl, mutation):
    table("Original inventory", "Text Physical No-last Split Unknown Short Final Main")
    data = dict(samples(repo, dl, mutation))
    table("Further exclusions in order", "Text Continuing Unreadable Starts Under-six Kept")
    for key, (n, readable, later, main) in data.items():
        row(key, n, n-readable, readable-later, later-len(main), len(main))
    table("Standardized shuffles", "Text Pages Lines Word-SD Null-SD Draws Mean Variance Mean-in-SE")
    pooled, checks, means, ready = [], [], [], {}
    for key, (_, _, _, main) in data.items():
        sd = pstdev(x for _, w in main for x in w)
        sigma, z, check = calibrate(key, main, sd, mutation)
        ready[key] = main, sd, sigma
        pooled.extend(z)
        if check:
            checks.append(check)
        means.append(fmean(z)*sqrt(len(z)))
        row(key, len(set(p for p, _ in main)), len(main), f"{sd:.5f}", f"{sigma:.7f}", len(z),
            f"{fmean(z):+.6f}", f"{pvariance(z):.6f}", f"{means[-1]:+.5f}")
        sys.stdout.flush()
    center, spread, worst = fmean(pooled), pvariance(pooled), max(map(abs, means))
    print(f"\n{len(pooled)} draws. Mean {center:+.6f}, variance {spread:.6f}, maximum absolute text mean in SE {worst:.5f}.")
    table("Planted slopes", "Text Trials Minimum Maximum Highest-upper Passes")
    for check in checks:
        row(*check)
    if (len(pooled) != 5400 or not prior.passes(center, spread, worst)
            or {c[0] for c in checks if c[-1] >= 18} != PLANTS):
        raise SystemExit("control gate failed")
    print("\nAll controls passed.")
    return ready


def measure(ready):
    table("Interior slopes", "Text Pages Lines Mean Low High Null-SD Mean/null-SD")
    results = {}
    for key, (main, sd, sigma) in ready.items():
        pages = [p for p, _ in main]
        values = [slope(w[1:-1], sd) for _, w in main]
        avg, low, high = results[key] = old.page_ci(pages, values)
        row(key, len(set(pages)), len(main), f"{avg:+.6f}", f"{low:+.6f}", f"{high:+.6f}",
            f"{sigma:.7f}", f"{avg/sigma:+.4f}")
    floor, label = min((r[0], k) for k, r in results.items() if "-" not in k)
    print(f"\nLowest manuscript mean is {label} at {floor:+.6f}.")
    for section in "AB":
        _, lo, hi = results["ZL3b-"+section]
        print(f"\nZL {section} — {decision(lo, hi, floor)}.")
    table("Interior thirds", "Text First Low High Last Low High")
    for key, (main, sd, _) in ready.items():
        pages = [p for p, _ in main]
        values = []
        for part in ("first", "last"):
            local = [slope(w[1:-1], sd, part) for _, w in main]
            values.extend(f"{v:+.6f}" for v in old.page_ci(pages, local))
        row(key, *values)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--controls", action="store_true")
    parser.add_argument("--mutate", choices=("variance", "limit", "edge", "split", "page", "plant",
                                             "list", "start", "unreadable", "short", "third", "noise",
                                             "sign", "touch"))
    args = parser.parse_args(sys.argv[5:])
    fixtures(args.mutate)
    print("# T687 · Inside-word length slopes")
    ready = screen(Path(sys.argv[1]), Path(sys.argv[4]), args.mutate)
    if not args.controls:
        measure(ready)
