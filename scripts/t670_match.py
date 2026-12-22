"""Compare the ends of word-count matched lines in the same paragraph."""
from collections import Counter
from math import fsum, isclose, sqrt
from pathlib import Path
from random import Random
from statistics import fmean, pstdev, pvariance
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t667_length as prior
from t667_length import row, table, old

ROOT = Path(__file__).resolve().parents[1] / "results"
lines = old.lines


def eligible(block, filtered):
    if filtered:
        main, last, _ = lines.collect([block], False)
        return [r[1] for r in main], [r[1] for r in last]
    _, entries, _ = block
    main, last = [], []
    for i, (_, words) in enumerate(entries):
        if not words or not words[-1]:
            continue
        w = tuple(len(lines.glyphs(word)) for word in words if word)
        if len(w) >= 4:
            (last if i+1 == len(entries) else main).append(w)
    return main, last


def choose(main, last, mutate=False):
    exact = [w for w in main if len(w) == len(last)]
    if exact and not mutate:
        return exact, "exact"
    return [w for w in main if abs(len(w)-len(last)) <= 1], "near"


def sample(name, blocks, filtered):
    main, last, matched = [], [], []
    counts = Counter()
    for block in blocks:
        page = block[0]
        a, b = eligible(block, filtered)
        main.extend((page, w) for w in a)
        last.extend((page, w) for w in b)
        if not b:
            counts["excluded"] += 1
            continue
        if len(b) != 1:
            raise ValueError("multiple ends in one paragraph")
        group, kind = choose(a, b[0])
        if group:
            counts[kind] += 1
            matched.append((page, group, b[0]))
        else:
            counts["unmatched"] += 1
    scale = pstdev(n for _, w in main for n in w)
    if filtered:
        text = (ROOT / "t667/tables.md").read_text()
        prefix = f"| {name} | {len(set(p for p, w in main))} | {len(main)} | {scale:.5f} |"
        if prefix not in text or f"| {name} | Final | {len(last)} |" not in text:
            raise ValueError("previous inventory or scale changed")
    if len(blocks) != counts["excluded"] + counts["unmatched"] + len(matched):
        raise ValueError("paragraph accounting failed")
    tag = name + ("-filter" if filtered else "-all")
    row(tag, len(blocks), len(main), len(last), counts["excluded"], counts["unmatched"],
        counts["exact"], counts["near"], len(matched), sum(len(g) for _, g, _ in matched),
        len(set(p for p, _, _ in matched)), f"{scale:.5f}")
    return tag, (main, last, matched, scale)


def interval(a, b=()):
    pages = list(dict.fromkeys(p for p, _ in [*a, *b]))
    rng = Random(670)

    def totals(group):
        c, s = Counter(), Counter()
        for p, v in group:
            c[p] += 1
            s[p] += v
        return np.array([c[p] for p in pages]), np.array([s[p] for p in pages])

    ca, sa = totals(a)
    cb, sb = totals(b)
    values = []
    while len(values) < 2000:
        take = np.array([rng.choices(range(len(pages)), k=len(pages)) for _ in range(2000-len(values))])
        na, nb = ca[take].sum(axis=1), cb[take].sum(axis=1)
        ok = (na > 0) & (nb > 0 if b else True)
        av = sa[take].sum(axis=1)[ok]/na[ok]
        if b:
            av -= sb[take].sum(axis=1)[ok]/nb[ok]
        values.extend(av)
    center = fmean(v for _, v in a) - (fmean(v for _, v in b) if b else 0)
    return center, *np.percentile(values, [2.5, 97.5])


def variance(w, sd, mutate=False):
    n = len(w)
    var = (n*sum(x*x for x in w)-sum(w)**2)/((n-1)*sd)**2
    if mutate:
        var += 1
    # Enumerate potential final positions in an order independent of the manuscript.
    ordered = sorted(w)
    vals = [old.d(ordered, sd, i) for i in range(n)]
    if abs(fmean(vals)) > 1e-12 or not isclose(var, pvariance(vals), abs_tol=1e-12):
        raise ValueError("position variance mismatch")
    return var


def sigma(matched, sd):
    return sqrt(fsum(variance(w, sd)+fsum(variance(u, sd) for u in g)/len(g)**2
                     for _, g, w in matched))/len(matched)


def contrasts(matched, sd, rng=None, shorten=0):
    def value(w):
        if rng is not None:
            w = sorted(w)
            rng.shuffle(w)
        return old.d(w, sd)
    return [(p, fmean(value(u) - max(shorten, 0) for u in g) - (value(w) + min(shorten, 0)))
            for p, g, w in matched]


def fixtures(mutation):
    prior.fixtures("")
    w, v, u = (2, 2, 2, 6), (3,)*5, (3,)*6
    if choose([w, v, w], w, mutation == "match") != ([w, w], "exact"):
        raise ValueError("priority or ties failed")
    if choose([u, w], v) != ([u, w], "near") or choose([w], u)[0]:
        raise ValueError("one-word fallback failed")
    block = ("p", [("", ["a"]*4), ("", [None, "a", "a", "a", "a"])], {"a": 2})
    if eligible(block, True) != ([], [(1,)*4]) or eligible(block, mutation == "filter") != ([(1,)*4], [(1,)*4]):
        raise ValueError("unknown opener handling failed")
    if eligible(("p", block[1]+[("", [None])], {}), False)[1]:
        raise ValueError("excluded final replaced")
    if interval([("p", 0), ("p", 0), ("p" if mutation == "page" else "q", 3)]) != (1, 0, 3):
        raise ValueError("page resampling failed")
    variance(w, 2, mutation == "variance")
    m = [("p", [w, w], w)]
    if not isclose(sigma(m, 2)**2, 1.5*variance(w, 2)):
        raise ValueError("paragraph variance mismatch")
    for step in (.3, -.3):
        if not isclose(contrasts(m, 2, shorten=-step if mutation == "plant" else step)[0][1], -step):
            raise ValueError("plant sign failed")


def control(tag, matched, scale):
    sd = sigma(matched, scale)
    rng = Random(670)
    series, trials = [], []
    for i in range(prior.N):
        state = rng.getstate()
        base = contrasts(matched, scale, rng)
        mean = fmean(v for _, v in base)
        series.append(mean/sd)
        if i < 20:
            bounds = []
            for delta in (.3, -.3):
                rng.setstate(state)
                values = contrasts(matched, scale, rng, delta)
                if not all(isclose(x-delta, y, abs_tol=1e-12) for (_, x), (_, y) in zip(base, values, strict=True)):
                    raise ValueError("plant changed the shuffled base")
                bounds.extend(interval(values)[1:])
            trials.append((tag, i+1, mean, *bounds))
    z = fmean(series)*sqrt(len(series))
    a, b = sum(t[4] < 0 for t in trials), sum(t[5] > 0 for t in trials)
    row(tag, f"{sd:.6f}", f"{fmean(series):+.6f}", f"{pvariance(series):.6f}",
        f"{1/sqrt(len(series)):.6f}", f"{z:+.5f}", a, b)
    return series, abs(z), min(a, b), trials


def screen(repo, dl):
    print("# T670 · Paragraph matching in Currier B")
    table("Inventory", "Sample Paragraphs Continuing Finals Ineligible-final Unmatched Exact Near Matched Matched-lines Pages Scale")
    data = dict(sample(name, blocks, flag) for name, blocks in lines.voynich(repo, dl)
                if name.endswith("-B") for flag in (True, False))
    if len(data) != 6:
        raise ValueError("missing reading")
    table("Shuffle and plant checks", "Sample Null-SD Mean Variance SE Mean-in-SE Continuing-hits Final-hits")
    controls = [control(tag, matched, scale) for tag, (_, _, matched, scale) in data.items()]
    pool = [v for draws, _, _, _ in controls for v in draws]
    worst = max(z for _, z, _, _ in controls)
    shuffle = prior.passes(fmean(pool), pvariance(pool), worst)
    plant = min(hits for _, _, hits, _ in controls) >= 18
    table("Pooled standardized draws", "Draws Mean Variance Max-abs-mean-in-SE Shuffle-pass Plant-pass")
    row(len(pool), f"{fmean(pool):+.6f}", f"{pvariance(pool):.6f}", f"{worst:.5f}", shuffle, plant)
    table("Planted page intervals", "Sample Trial Base Continuing-low Continuing-high Final-low Final-high")
    for _, _, _, trials in controls:
        for tag, i, *values in trials:
            row(tag, i, *(f"{v:+.6f}" for v in values))
    if not shuffle or not plant:
        print("\nControl failed. No observed matched or unmatched contrasts computed.")
        raise SystemExit("calibration failed")
    return data


if __name__ == "__main__":
    fixtures(next((arg.split("=")[1] for arg in sys.argv if arg.startswith("--mutate=")), ""))
    if "--fixture" not in sys.argv:
        screen(Path(sys.argv[1]), Path(sys.argv[4]))
