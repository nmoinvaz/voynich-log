"""Codebook fit, revision 2 (2026-12-17), written after revision 1's positive control failed.

Cause of the failure, measured: the same setting on the same chant sample with two seeds gave
lag 1 of 1.21 and 1.38, wider than the fixed +-10% tolerance, so no grid point could match.
Changes, nothing else:
  - each setting's statistics are the mean of 3 seeds, 60,000 output words each;
  - tolerance per statistic (log scale) = 2 x sqrt(Voynich SE^2 + generator SD^2 / 3), where the
    Voynich SE comes from 500 page bootstraps (300-word pages) and the generator SD from 5 seeds at
    the control setting; types and top-10 share keep at least +-15%;
  - the search runs on three chant samples (first sources, last sources, random chant order).
Model, grid, targets, controls and rule are as in codebook_fit.py. For the positive control the
target's own noise is one generator run, so its tolerance uses the generator SD in place of the
Voynich SE. If a control fails again, the test has no power here and the answer is: undecided.
"""
import math
import random
import statistics
import sys
from collections import Counter
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import codebook_fit as cf  # noqa: E402
import datatypes_screen as ds  # noqa: E402
import repeat_screen as rs  # noqa: E402

SEEDS, OUT_N = (7, 8, 9), 60_000
KNOWN = (0.5, 32, True, 0.3, 500, 1)
_DATA = {}


def init(data):
    cf.OUT_N = OUT_N
    _DATA.update(data)


def mean_stats(key, cfg, seeds=SEEDS):
    stream, counts = _DATA[key]
    runs = [cf.stats(cf.encode(stream, counts, *cfg, seed=s)) for s in seeds]
    return tuple(statistics.fmean(r[i] for r in runs) for i in range(5))


def task(args):
    key, cfg = args
    return key, cfg, mean_stats(key, cfg)


def page_counts(words):
    pages = []
    for i in range(0, len(words) - rs.PAGE + 1, rs.PAGE):
        s = words[i:i + rs.PAGE]; c = Counter(s); n = len(s)
        p = sum(v * (v - 1) for v in c.values()) / (n * (n - 1))
        pages.append([(sum(s[j] == s[j + k] for j in range(n - k)), p * (n - k)) for k in range(1, 11)])
    return pages


def boot_se(words, reps=500, seed=3):
    """Relative (log) SE of lag 1, lag 2 and mean lags 3-10 from page resampling."""
    pages, rng, out = page_counts(words), random.Random(seed), []
    for _ in range(reps):
        pick = [rng.choice(pages) for _ in pages]
        r = [sum(p[k][0] for p in pick) / sum(p[k][1] for p in pick) for k in range(10)]
        out.append((math.log(r[0]), math.log(r[1]), math.log(sum(r[2:]) / 8)))
    return [statistics.stdev(x[i] for x in out) for i in range(3)]


def distance(st, target, tol):
    if min(st) <= 0:
        return math.inf
    return max(abs(math.log(a / b)) / t for a, b, t in zip(st, target, tol))


if __name__ == "__main__":
    vy = rs.voynich_by_language()
    ch = ds.chants()
    rng = random.Random(3)
    samples = {"first": ch, "last": ch[::-1], "random": rng.sample(ch, len(ch))}
    data = {}
    for name, rows in samples.items():
        mu = ds.melody_units(rows)
        for unit in ("note", "neume", "syllable", "sung word"):
            data[name, unit] = (mu[unit][:120_000], Counter(mu[unit]))
    latin = rs.bible_words(rs.BIBLES / "Latin.xml")
    data["latin", "word"] = (latin[:120_000], Counter(latin))
    init(data)

    runs = [mean_stats(("first", "syllable"), KNOWN, seeds=(s,)) for s in (11, 12, 13, 14, 15)]
    gen_sd = [statistics.stdev(math.log(r[i]) for r in runs) for i in range(5)]
    targets, tols = {}, {}
    for L in "AB":
        se = boot_se(vy[L])
        targets[L] = cf.stats(vy[L])
        tols[L] = [max(math.log(1.15), 2 * gen_sd[i] / math.sqrt(3)) for i in range(2)] + \
                  [2 * math.sqrt(se[i] ** 2 + gen_sd[i + 2] ** 2 / 3) for i in range(3)]
    ctl_tol = [max(math.log(1.15), 2 * math.sqrt(gen_sd[i] ** 2 * (1 + 1 / 3))) if i < 2
               else 2 * math.sqrt(gen_sd[i] ** 2 * (1 + 1 / 3)) for i in range(5)]
    names = ["types", "top-10", "lag 1", "lag 2", "mean 3-10"]
    print("| Tolerance (+-%) | " + " | ".join(names) + " |\n|---|" + "---:|" * 5)
    for k, t in list(tols.items()) + [("control", ctl_tol)]:
        print(f"| {k} | " + " | ".join(f"{math.exp(x) - 1:.0%}" for x in t) + " |")
    print("Generator SD (one seed, log): " + ", ".join(f"{n} {x:.3f}" for n, x in zip(names, gen_sd)))

    ctl_target = mean_stats(("last", "syllable"), KNOWN, seeds=(99,))
    jobs = [(("first", "syllable"), c) for c in cf.grid((1,))]
    jobs += [(("latin", "word"), c) for c in cf.grid((1,))]
    for name in samples:
        for unit in ("note", "neume", "syllable", "sung word"):
            jobs += [((name, unit), c) for c in cf.grid((1, 2, 4) if unit == "sung word" else (1,))]
    with Pool(8, initializer=init, initargs=(data,)) as pool:
        res = pool.map(task, jobs, chunksize=4)

    ctl = [(distance(st, ctl_target, ctl_tol), cfg) for (key, cfg, st) in res[:420]]
    ctl.sort()
    known_d = [d for d, c in ctl if c == KNOWN][0]
    print(f"\nPositive control target {cf.st_str(ctl_target)}: {sum(d <= 1 for d, _ in ctl)} settings match; "
          f"true setting distance {known_d:.2f}; closest {cf.cfg_str(ctl[0][1])} ({ctl[0][0]:.2f})")
    lat = [(min(distance(st, targets[L], tols[L]) for L in "AB"), cfg, st) for (key, cfg, st) in res[420:840]]
    lat.sort(key=lambda x: x[0])
    print(f"Negative control (Latin words): {sum(d <= 1 for d, _, _ in lat)} settings match; "
          f"closest {lat[0][0]:.2f} with {cf.st_str(lat[0][2])}")
    if not any(d <= 1 for d, _ in ctl) or any(d <= 1 for d, _, _ in lat):
        sys.exit("Control failed: undecided.")

    print("\n| Sample | Unit | Settings | Match A | Match B | Closest A (dist) | Stats | Closest B (dist) | Stats |")
    print("|---|---|---:|---:|---:|---|---|---|---|")
    groups = {}
    for key, cfg, st in res[840:]:
        groups.setdefault(key, []).append((cfg, st))
    hits = []
    for key, items in groups.items():
        row = [f"| {key[0]} | {key[1]} | {len(items)}"]
        for L in "AB":
            ds_ = sorted(((distance(st, targets[L], tols[L]), cfg, st) for cfg, st in items), key=lambda x: x[0])
            row.append(str(sum(d <= 1 for d, _, _ in ds_)))
            hits += [(L, key, d, cfg, st) for d, cfg, st in ds_ if d <= 1]
            groups[key, L] = ds_[0]
        for L in "AB":
            d, cfg, st = groups[key, L]
            row.append(f"{cf.cfg_str(cfg)} ({d:.2f}) | {cf.st_str(st)}")
        print(" | ".join(row) + " |")
    print(f"\n{len(hits)} matches")
    for L, key, d, cfg, st in sorted(hits, key=lambda x: x[2])[:15]:
        print(f"match {L} {key[0]} {key[1]}: {cf.cfg_str(cfg)} ({d:.2f}) {cf.st_str(st)}")
