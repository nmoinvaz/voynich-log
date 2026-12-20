"""Can a codebook turn chant melody into Voynich-like word statistics? Fixed before running (2026-12-17).

Model: each chant unit (note, neume, sung syllable or sung word) is written as one Voynich word.
  h_u spellings per unit: h_u = max(1, round(s * (n_u / n_max) ** alpha)); alpha 0 = same for all,
    1 = in proportion to frequency (nomenclator style). s in 1..512 (powers of 2).
  Spelling choice per occurrence: uniform or Zipf (weight 1/i).
  Fillers: a share f of output words are nulls from a pool of N types (Zipf). f in 0..0.45.
  Merging (sung word only): m units share one spelling set, m in 1, 2, 4.
Targets, word level, key-free: types per 10,000 words; share of the 10 commonest words; same-word
  ratio at lag 1, lag 2 and mean of lags 3-10 (page-shuffle baseline, 300-word pages).
Match: all five within tolerance of Voynich A, or all five within tolerance of Voynich B.
  Tolerance: types and top-10 share +-15%; the three ratios +-10%.
Source: first chant units in manuscript order, about 30,000 output words per setting, seed fixed.
Controls, scored first:
  positive: a known setting (syllable, alpha .5, s 32, Zipf, f .3, N 500) applied to the last
    sources with another seed must be matched by some grid setting on the main source;
  negative: Latin Bible words as the source unit must match neither Voynich A nor B.
Rule: the codebook-melody idea survives if any setting matches A or B. Otherwise it fails for
  this model family. A match is a fit, not a reading.
"""
import math
import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import datatypes_screen as ds  # noqa: E402
import repeat_screen as rs  # noqa: E402

OUT_N, LAGS = 30_000, range(1, 11)
TOL = (0.15, 0.15, 0.10, 0.10, 0.10)
S_GRID = [2 ** i for i in range(10)]


def stats(words):
    p = rs.ratios(words, LAGS)
    top = sum(v for _, v in Counter(words).most_common(10)) / len(words)
    return (len(set(words[:10_000])), top, p[0], p[1], sum(p[2:]) / 8)


def distance(st, target):
    """Largest deviation in units of tolerance; <= 1 is a match."""
    return max(abs(math.log(a / b)) / math.log(1 + t) for a, b, t in zip(st, target, TOL))


def encode(stream, counts, alpha, s, zipf, f, n_null, m, seed):
    rng = random.Random(seed)
    types = sorted(counts, key=lambda u: (-counts[u], str(u)))
    order = types[:]
    rng.shuffle(order)
    group = {u: i // m for i, u in enumerate(order)}
    gcount = Counter()
    for u, v in counts.items():
        gcount[group[u]] += v
    top = max(gcount.values())
    h = {g: max(1, round(s * (v / top) ** alpha)) for g, v in gcount.items()}
    def weights(k):
        w = [1 / (i + 1) if zipf else 1.0 for i in range(k)]
        acc, out = 0.0, []
        for x in w:
            acc += x; out.append(acc)
        return out
    cum = {}
    null_cum = weights(n_null)
    out = []
    for u in stream:
        while f and rng.random() < f:
            out.append(f"n{rng.choices(range(n_null), cum_weights=null_cum)[0]}")
        g = group[u]
        if h[g] == 1:
            out.append(f"g{g}")
            continue
        if h[g] not in cum:
            cum[h[g]] = weights(h[g])
        out.append(f"g{g}.{rng.choices(range(h[g]), cum_weights=cum[h[g]])[0]}")
        if len(out) >= OUT_N:
            break
    return out


def grid(merge):
    for alpha in (0, 0.5, 1):
        for s in S_GRID:
            for zipf in (False, True):
                for f, n_null in [(0, 1)] + [(f, n) for f in (0.15, 0.3, 0.45) for n in (20, 500)]:
                    for m in merge:
                        yield alpha, s, zipf, f, n_null, m


def search(stream, counts, targets, merge=(1,), seed=7):
    best = {k: (1e9, None, None) for k in targets}
    matches = {k: [] for k in targets}
    for cfg in grid(merge):
        st = stats(encode(stream, counts, *cfg, seed=seed))
        for k, t in targets.items():
            d = distance(st, t)
            if d <= 1:
                matches[k].append(cfg)
            if d < best[k][0]:
                best[k] = (d, cfg, st)
    return best, matches


def cfg_str(c):
    a, s, z, f, n, m = c
    return f"alpha {a}, s {s}, {'Zipf' if z else 'uniform'}, nulls {f:.0%}" + (f" of {n}" if f else "") + (f", merge {m}" if m > 1 else "")


def st_str(st):
    return f"{st[0]:,} | {st[1]:.1%} | {st[2]:.2f} | {st[3]:.2f} | {st[4]:.2f}"


if __name__ == "__main__":
    vy = rs.voynich_by_language()
    targets = {L: stats(vy[L]) for L in "AB"}
    print("| Target | Types/10k | Top-10 share | Lag 1 | Lag 2 | Mean 3-10 |\n|---|---:|---:|---:|---:|---:|")
    for L, t in targets.items():
        print(f"| Voynich {L} | {st_str(t)} |")
    ch = ds.chants()
    main, last = ds.melody_units(ch), ds.melody_units(ch[::-1])

    known = (0.5, 32, True, 0.3, 500, 1)
    counts = Counter(main["syllable"])
    ctl_target = stats(encode(last["syllable"], Counter(last["syllable"]), *known, seed=99))
    best, matches = search(main["syllable"], counts, {"control": ctl_target})
    found = known in matches["control"]
    print(f"\nPositive control target: {st_str(ctl_target)}")
    print(f"  {len(matches['control'])} grid settings match; true setting among them: {found}; "
          f"closest: {cfg_str(best['control'][1])} (distance {best['control'][0]:.2f})")
    latin = rs.bible_words(rs.BIBLES / "Latin.xml")
    best_l, matches_l = search(latin, Counter(latin), targets)
    print(f"Negative control (Latin words): matches A {len(matches_l['A'])}, B {len(matches_l['B'])}; "
          f"closest A {best_l['A'][0]:.2f} ({st_str(best_l['A'][2])}), B {best_l['B'][0]:.2f}")
    if not matches["control"] or matches_l["A"] or matches_l["B"]:
        sys.exit("Control failed; chant not scored.")

    print("\n| Unit | Settings | Match A | Match B | Closest to A (distance) | Its stats | Closest to B (distance) | Its stats |")
    print("|---|---:|---:|---:|---|---|---|---|")
    allm = {}
    for unit in ("note", "neume", "syllable", "sung word"):
        merge = (1, 2, 4) if unit == "sung word" else (1,)
        best, matches = search(main[unit], Counter(main[unit]), targets, merge)
        allm[unit] = matches
        n = sum(1 for _ in grid(merge))
        print(f"| {unit} | {n} | {len(matches['A'])} | {len(matches['B'])} | {cfg_str(best['A'][1])} ({best['A'][0]:.2f}) | "
              f"{st_str(best['A'][2])} | {cfg_str(best['B'][1])} ({best['B'][0]:.2f}) | {st_str(best['B'][2])} |")
    for unit, m in allm.items():
        for L in "AB":
            for c in m[L][:5]:
                print(f"match {unit} {L}: {cfg_str(c)}")
