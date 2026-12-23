"""T1652: the q-next gap after sh/ch twins at a fixed place on the line. Method: results/t1652/plan.md."""
import json
import math
import random
import sys
from collections import defaultdict
from operator import add
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from t1652_twins import FILES, read  # noqa: E402,F401

OUT = ROOT / "results" / "t1652"
SEED, PERMUTATIONS, COPIES, LINK, BINS, EPS = 1652, 10000, 20, 0.08, 5, 1e-12


def twin_lists():
    stored = json.loads((OUT / "twins.json").read_text())
    return {name: [(a, b) for a, b, _, _ in pairs] for name, pairs in stored.items()}


def fifth(i, n):
    """Bin of word i of n by rightwardness i/(n-1), in integers."""
    return min(BINS - 1, BINS * i // (n - 1))


def tokens(lines, pairs):
    """(twin, bin, next bin, is sh, next starts with q, Currier language) per twin word with a successor."""
    side = {w: (t, s) for t, pair in enumerate(pairs) for s, w in enumerate(pair)}
    out = []
    for lang, _, words in lines:
        n = len(words)
        for i in range(n - 1):
            if words[i] in side:
                t, sh = side[words[i]]
                out.append((t, fifth(i, n), fifth(i + 1, n), sh, int(words[i + 1].startswith("q")), lang))
    return out


def grouped(rows):
    """(twin, bin, next bin) -> [(is sh, q), ...], in sorted key order."""
    out = defaultdict(list)
    for t, b1, b2, sh, q, _ in rows:
        out[t, b1, b2].append((sh, q))
    return dict(sorted(out.items()))


def cells(groups):
    """(bin, next bin) -> [sh tokens, ch tokens, q after sh, q after ch]."""
    out = defaultdict(lambda: [0, 0, 0, 0])
    for (_, b1, b2), members in groups.items():
        c = out[b1, b2]
        for sh, q in members:
            c[0 if sh else 1] += 1
            c[2 if sh else 3] += q
    return dict(sorted(out.items()))


def weights(table):
    """Over cells with both forms: const and coef so that the gap is const + sum coef * (q after sh)."""
    present = {k: c for k, c in table.items() if c[0] and c[1]}
    total = sum(c[0] + c[1] for c in present.values())
    coef = {k: (c[0] + c[1]) / total * (1 / c[0] + 1 / c[1]) for k, c in present.items()}
    const = -sum((c[0] + c[1]) / total * (c[2] + c[3]) / c[1] for c in present.values())
    return const, coef


def gaps(groups):
    table = cells(groups)
    both = [c for c in table.values() if c[0] and c[1]]
    if not both:
        return None
    nsh, nch, qsh, qch = (sum(c[i] for c in both) for i in range(4))
    stratified = sum((c[0] + c[1]) * (c[2] / c[0] - c[3] / c[1]) for c in both) / (nsh + nch)
    unstratified = qsh / nsh - qch / nch
    return {"stratified": stratified, "unstratified": unstratified,
            "share": stratified / unstratified if unstratified > 0 else None,
            "sh": nsh, "ch": nch, "q_after_sh": qsh, "q_after_ch": qch, "cells": len(both)}


def margins(members):
    return len(members), sum(sh for sh, _ in members), sum(q for _, q in members)


def hypergeometric(n, a, k):
    """Law of the q count among the a sh labels when labels are permuted over n tokens, k of them q."""
    support = range(max(0, a - (n - k)), min(a, k) + 1)
    total = math.comb(n, a)
    return support, [math.comb(k, h) * math.comb(n - k, a - h) / total for h in support]


def null(groups, permutations=PERMUTATIONS):
    """Stratified gaps under permutation of sh/ch labels within twin x stratum."""
    const, coef = weights(cells(groups))
    rnd = random.Random(SEED)
    out = [const] * permutations
    for (_, b1, b2), members in groups.items():
        c = coef.get((b1, b2))
        if c is None:
            continue
        support, probability = hypergeometric(*margins(members))
        if len(support) == 1:
            out = [v + c * support[0] for v in out]
        else:
            draws = rnd.choices(support, probability, k=permutations)
            out = list(map(add, out, map(c.__mul__, draws)))
    return out


def test(rows, permutations=PERMUTATIONS):
    groups = grouped(rows)
    result = gaps(groups)
    if result is None:
        return None
    values = null(groups, permutations)
    observed = result["stratified"]
    result["p"] = (1 + sum(v >= observed - EPS for v in values)) / (1 + permutations)
    mean = sum(values) / permutations
    result["null_mean"] = mean
    result["null_sd"] = math.sqrt(sum((v - mean) ** 2 for v in values) / permutations)
    return result


def planted(rows, k):
    """Labels permuted within twin x stratum, then q set after each sh with probability LINK."""
    rnd = random.Random(f"{SEED}:planted:{k}")
    out = []
    for (t, b1, b2), members in grouped(rows).items():
        n, a, _ = margins(members)
        chosen = set(rnd.sample(range(n), a))
        for i, (_, q) in enumerate(members):
            sh = int(i in chosen)
            if sh and rnd.random() < LINK:
                q = 1
            out.append((t, b1, b2, sh, q, "?"))
    return out


def forecast(rows, alpha=0.01):
    """Normal approximation to the share of planted copies passing, from twin x stratum margins."""
    groups = grouped(rows)
    _, coef = weights(cells(groups))
    mean = var_copy = var_null = 0.0
    for (_, b1, b2), members in groups.items():
        c = coef.get((b1, b2))
        n, a, k = margins(members)
        if c is None or n < 2:
            continue
        share_ch = (n - a) / n
        fresh = a - a * k / n  # expected sh successors not already q
        added = LINK * fresh
        var_h = a * (n - a) * k * (n - k) / (n * n * (n - 1))
        mean += c * added * share_ch
        var_copy += c * c * ((1 - LINK * share_ch) ** 2 * var_h + share_ch ** 2 * LINK * (1 - LINK) * fresh)
        k2 = k + added
        var_null += c * c * a * (n - a) * k2 * (n - k2) / (n * n * (n - 1))
    normal = __import__("statistics").NormalDist()
    cut = normal.inv_cdf(1 - alpha) * math.sqrt(var_null)
    power = normal.cdf((mean - cut) / math.sqrt(var_copy))
    return {"planted_gap": mean, "copy_sd": math.sqrt(var_copy), "null_sd": math.sqrt(var_null),
            "critical_gap": cut, "power": power}


def verdict(result):
    share, p = result["share"], result["p"]
    if p > 0.05 or (share is not None and share < 0.25):
        return "refuted"
    if p < 0.01 and share is not None and share >= 0.5:
        return "supported"
    return "mixed"


def dump(name, data):
    (OUT / name).write_text(json.dumps(data, indent=1, sort_keys=True) + "\n", encoding="utf-8")


def check():
    assert [fifth(i, 6) for i in range(6)] == [0, 1, 2, 3, 4, 4]
    toy = [("A", "1", ["shy", "qo", "chy", "a"])]
    assert tokens(toy, [("chy", "shy")]) == [(0, 0, 1, 1, 1, "A"), (0, 3, 4, 0, 0, "A")]
    rows = [(0, 0, 0, 1, 1, "A")] * 3 + [(0, 0, 0, 1, 0, "A")] + [(0, 0, 0, 0, 1, "A")] + \
           [(0, 0, 0, 0, 0, "A")] * 3 + [(1, 1, 1, 1, 1, "A")]
    g = grouped(rows)
    r = gaps(g)
    assert r["stratified"] == r["unstratified"] == 0.5 and r["share"] == 1 and r["cells"] == 1
    const, coef = weights(cells(g))
    assert abs(const + coef[0, 0] * 3 - 0.5) < EPS
    support, probability = hypergeometric(8, 4, 4)
    assert list(support) == [0, 1, 2, 3, 4] and abs(sum(probability) - 1) < EPS
    assert abs(probability[3] + probability[4] - 17 / 70) < EPS
    exact = sum(v >= 0.5 - EPS for v in null(g, 20000)) / 20000
    assert abs(exact - 17 / 70) < 0.015
    copy = grouped(planted(rows, 0))
    assert [margins(m)[:2] for m in copy.values()] == [margins(m)[:2] for m in g.values()]
    assert verdict({"share": 0.6, "p": 0.001}) == "supported"
    assert verdict({"share": 0.2, "p": 0.001}) == "refuted"
    assert verdict({"share": 0.9, "p": 0.06}) == "refuted"
    assert verdict({"share": 0.4, "p": 0.001}) == "mixed"
    assert verdict({"share": 0.6, "p": 0.02}) == "mixed"
    print("check passed")


if __name__ == "__main__":
    check()
