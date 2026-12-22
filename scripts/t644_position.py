"""Check whether a skew in line order is specific to immediate neighbors."""
from collections import Counter
from fractions import Fraction
from itertools import permutations, product
from pathlib import Path
from random import Random
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t643_order as study
from t643_order import ex
from t636_roles import row, table

N = 5000
TARGET = {"ZL3b": (63, 40), "IT2a": (62, 39)}


def encode(data, xy):
    return ["".join("q" if g == xy[0] else "c" if g == xy[1] else "o" for g in para)
            for para, page, quire in data]


def load(path):
    base = study.load(path)
    rows, hdr = study.roles.lines_from(path), study.roles.headers(path)
    data = []
    for lang in "AB":
        for p in study.roles.original.T.build(rows, lang, hdr):
            page = p["page"]
            data.append(([line[0][0] for line in p["lines"]], page, hdr[page]["Q"]))
    if encode(data, ("q", "ch")) != base["A"] + base["B"]:
        raise ValueError("opening stream differs from T643")
    return data


def conditional(p, mutate):
    n = sum(ex.tally(p))
    return {f: m for (f, r), m in ex.distribution(p).items() if f+r == n or mutate}


def orientation(items):
    mass = {0: 1}
    for item in items:
        if len(item) == 1 and 0 in item:
            continue
        new = Counter()
        for i, m in item.items():
            for j, n in mass.items():
                new[i+j] += m*n
        mass = new
    return mass


def block_order(n, offset, rng, mutate=False):
    order = list(range(n))
    end = n-1
    start = 2
    width = offset or 3
    while start < end:
        stop = min(end, start+width)
        part = order[start:stop]
        rng.shuffle(part)
        order[start:stop] = part
        start, width = stop, 3
    if mutate:
        order[0], order[1] = order[1], order[0]
    return order


def difference(a, step):
    u, v = a[..., :-step], a[..., step:]
    return ((u == 1) & (v == -1)).sum(axis=-1) - ((u == -1) & (v == 1)).sum(axis=-1)


def fixture(mutation):
    paras = ["oqcoqo", "ocqcooo"]
    brute = Counter()
    for trial in product(*(set(permutations(p[2:-1])) for p in paras)):
        text = [p[:2]+''.join(mid)+p[-1] for p, mid in zip(paras, trial)]
        if all(p.count("qc")+p.count("cq") == t.count("qc")+t.count("cq")
               for p, t in zip(paras, text)):
            brute[sum(t.count("qc") for t in text)] += 1
    if orientation([conditional(p, mutation == "condition") for p in paras]) != brute:
        raise ValueError("conditional distribution mismatch")
    rng = Random(644)
    for offset in range(3):
        for n in range(1, 16):
            order = block_order(n, offset, rng, mutation == "block" and n > 1)
            for i, j in enumerate(order):
                if i < 2 or i == n-1:
                    if i != j:
                        raise ValueError("fixed boundary moved")
                elif (i-2-offset)//3 != (j-2-offset)//3:
                    raise ValueError("crossed block boundary")
    sample = np.array([1, -1, 0, 1, -1])
    if mutation == "distance":
        sample[0] = 0
    if [difference(sample, i) for i in (1, 2, 3)] != [2, -1, 0]:
        raise ValueError("distance mismatch")


def simulate(paras):
    rng = Random(644)
    draws = {}
    for idx, p in enumerate(paras):
        if "q" not in p or "c" not in p or len(p) < 5:
            continue
        n = len(p)
        local = np.array([block_order(n, rng.randrange(3), rng) for _ in range(N)], np.int32)
        free = np.tile(np.arange(n, dtype=np.int32), (N, 1))
        for row_ids in free:
            mid = list(range(2, n-1))
            rng.shuffle(mid)
            row_ids[2:-1] = mid
        draws[idx] = local, free
    return draws


def stats(paras, draws):
    # Fixed contributions cancel in simulated tails. Keep them in observed counts.
    obs = np.zeros((len(paras), 4), dtype=int)
    delta = {}
    masses = []
    for i, p in enumerate(paras):
        masses.append(conditional(p, False))
        if "q" not in p or "c" not in p:
            continue
        a = np.array([{"q": 1, "c": -1, "o": 0}[g] for g in p], dtype=np.int8)
        obs[i] = [p.count("qc"), *(difference(a, j) for j in (1, 2, 3))]
        if i in draws:
            local, free = draws[i]
            unrestricted = a[free]
            delta[i] = np.stack([difference(a[local], 1), difference(unrestricted, 2),
                                 difference(unrestricted, 3)]) - obs[i, 1:, None]
    den = np.array([[max(0, len(p)-step) for step in (1, 2, 3)] for p in paras])
    return obs, den, masses, delta


def test(metrics, omit=frozenset()):
    obs, den, masses, delta = metrics
    keep = [i for i in range(len(obs)) if i not in omit]
    totals = obs[keep].sum(axis=0)
    ratios = totals[1:]/den[keep].sum(axis=0)
    dist = orientation(masses[i] for i in keep)
    pf = Fraction(sum(n for f, n in dist.items() if f >= totals[0]), sum(dist.values()))
    diff = sum((values for i, values in delta.items() if i not in omit), np.zeros((3, N), int))
    ps = (1+(diff >= 0).sum(axis=1))/(N+1)
    parts = [pf < Fraction(1, 100), ps[0] < .01, ratios[0] > max(ratios[1:])]
    return totals, ratios, [float(pf), *ps], parts

def pull(p, keys, strength):
    if len(p) < 5:
        return p
    shift = {"q": -strength, "c": strength, "o": 0}
    ranked = sorted(zip(keys, p[2:-1]), key=lambda item: item[0]+shift[item[1]])
    return p[:2] + "".join(g for _, g in ranked) + p[-1]


def drift_grid(name, paras, rng):
    # Paragraphs without both openings contribute zero at every strength.
    usable = [p for p in paras if "q" in p and "c" in p]
    grid = [i/10 for i in range(11)]
    sums = np.zeros((11, 2), int)
    for _ in range(500):
        text = study.shuffled(usable, rng)
        keys = [[rng.random() for _ in p[2:-1]] for p in text]
        for j, strength in enumerate(grid):
            lines = [pull(p, u, strength) for p, u in zip(text, keys)]
            f, r = ex.totals(lines)
            sums[j] += (f, f-r)
    best = min(range(11), key=lambda j: (abs(sums[j, 1]-500*TARGET[name][1]), -j))
    for i, (f, d) in enumerate(sums/500):
        row(name, f"{grid[i]:.1f}", f"{f:.3f}", f"{d:.3f}", "yes" if i == best else "")
    return grid[best]


def calibrate(name, paras, draws, rng, strength):
    target = TARGET[name][0]
    tables = ex.conditional_tables(paras, "forward")
    ok = True
    for label in ("ordered", "drift"):
        parts = np.zeros(3, int)
        calls = 0
        for _ in range(20):
            base = study.shuffled(paras, rng)
            if label == "ordered":
                text = ex.condition(base, "forward", target, tables, rng)
                study.check(paras, text, "forward", target)
            else:
                text = [pull(p, [rng.random() for _ in p[2:-1]], strength) for p in base]
            flags = test(stats(text, draws))[3]
            parts += flags
            calls += all(flags)
        passed = calls >= 18 if label == "ordered" else calls <= 1
        row(name, label, *parts, calls, "pass" if passed else "fail")
        ok &= passed
    return ok


def measure(name, data, xy, draws):
    paras = encode(data, xy)
    metrics = stats(paras, draws)
    totals, ratios, ps, flags = test(metrics)
    row(name, *xy, *totals, *(f"{v:.6f}" for v in ratios), *(f"{v:.7g}" for v in ps))
    influence = []
    if xy == ("q", "ch"):
        for level, col in [("Page", 1), ("Quire", 2)]:
            groups = {}
            for i, item in enumerate(data):
                groups.setdefault(item[col], set()).add(i)
            values = {key: test(metrics, omit)[2] for key, omit in groups.items()}
            for i, stat in enumerate(("Orientation", "Blocks", "Distance-2", "Distance-3")):
                worst = max(groups, key=lambda k: values[k][i])
                influence.append((name, level, len(groups), stat, worst, f"{values[worst][i]:.7g}"))
    return all(flags), ps[1] > .05, influence


def main(repo, mutation):
    fixture(mutation)
    data = {name: load(repo / "voynich_20261028/data" / f"{name}-n.txt") for name in TARGET}
    print("# T644 · Orientation and position")
    table("Unconditioned drift, 500 draws per strength", "Reading Strength Mean-F Mean-D Chosen")
    controls = {}
    for name, contents in data.items():
        paras = encode(contents, ("q", "ch"))
        rng = Random(644)
        strength = drift_grid(name, paras, rng)
        controls[name] = paras, simulate(paras), rng, strength
    table("Controls out of 20", "Reading Plant Orientation Blocks Distance Joint Status")
    passed = [calibrate(name, *args) for name, args in controls.items()]
    if not all(passed):
        print("\nCalibration failed. No manuscript scores.")
        raise SystemExit("Calibration failed")
    table("Pooled measurements", "Reading Above Below F D1 D2 D3 Rate1 Rate2 Rate3 p-orient p-block p2 p3")
    primary = []
    for name, contents in data.items():
        for xy in (("q", "ch"), ("o", "q"), ("d", "q")):
            draws = controls[name][1] if xy == ("q", "ch") else simulate(encode(contents, xy))
            result = measure(name, contents, xy, draws)
            if xy == ("q", "ch"):
                primary.append(result)
    table("Largest omission p for q above ch", "Reading Unit Groups Test Omitted p")
    for _, _, items in primary:
        for item in items:
            row(*item)
    print("\n" + ("Immediate-neighbor rule." if all(x[0] for x in primary)
                   else "Drift." if all(x[1] for x in primary) else "Mixed."))


if __name__ == "__main__":
    main(Path(sys.argv[1]), next((s.split("=")[1] for s in sys.argv if s.startswith("--mutate=")), ""))
