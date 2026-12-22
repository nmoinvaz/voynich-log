"""Consecutive openings with paragraph roles held fixed. See results/t636/plan.md."""
from collections import Counter, defaultdict
from itertools import permutations, product
import json
from pathlib import Path
from random import Random
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t635_adjacent import STORED, expected, headers, lines_from, original


def role(d, i):
    last = i+1 == d.n or d.page[i+1] != d.page[i] or d.pos[i+1] == 0
    if d.pos[i] == 0:
        return "only" if last else "first"
    if last:
        return "last"
    return "second" if d.pos[i] == 1 else "middle"


def pools(d, scope):
    groups = defaultdict(list)
    keys = []
    for i, area in enumerate(d.page if scope == "page" else d.sec):
        key = (area, role(d, i))
        keys.append(key)
        groups[key].append(i)
    return keys, groups


def edges(d):
    a, b = d.pairs(d.order())
    return {name: (a[mask], b[mask])
            for name, mask in (("within", d.pos[b] > 0), ("across", d.pos[b] == 0))}


def mean(d, keys, groups, pair, mutate=False):
    totals = {k: np.bincount(d.fg[v], minlength=d.G) for k, v in groups.items()}
    out = np.zeros((d.G, d.G))
    for (u, v), n in Counter((keys[i], keys[j]) for i, j in zip(*pair)).items():
        counts = np.outer(totals[u], totals[v])
        if u == v and not mutate:
            counts -= np.diag(totals[u])
        out += n * counts / counts.sum()
    return out


def gallows(d, matrix):
    return matrix[np.ix_(d.galid, d.galid)].sum()


def baseline(d, name, mutate):
    # Enumerate all ordered distinct line choices with a moving lower flag.
    base = np.zeros((2, d.G, d.G))
    for page in np.unique(d.page):
        lines = np.flatnonzero(d.page == page)
        for i, j in permutations(lines, 2):
            across = (d.pos[j] == 0) != mutate
            base[int(across), d.fg[i], d.fg[j]] += 1/len(lines)
    if not np.allclose(base[0], expected(d), atol=1e-8, rtol=0):
        raise ValueError("moving lower flag disagrees with T635")
    values = [gallows(d, m) for m in base]
    saved = {("ZL3b", "A"): [22.440, 26.937], ("ZL3b", "B"): [48.604, 101.504],
             ("IT2a", "A"): [22.211], ("IT2a", "B"): [47.980]}
    for actual, target in zip(values, saved[name, d.lang]):
        if round(actual, 3) != target:
            raise ValueError("T635 baseline mismatch")
    return values


def draw(n, groups, rng):
    order = list(range(n))
    for group in groups.values():
        if len(group) > 1:
            copy = group.copy()
            rng.shuffle(copy)
            for i, j in zip(group, copy):
                order[i] = j
    return np.array(order)


def count(flags, pair):
    a, b = pair
    return int(np.count_nonzero(flags[a] & flags[b]))


def plant(d, keys, groups, pair, order, rng):
    order = order.copy()
    flags = d.gal[order]
    a, b = pair
    adjacent = defaultdict(list)
    for i, j in zip(a, b):
        adjacent[i].append(j)
        adjacent[j].append(i)
    start = remaining = count(flags, pair)
    goal = start // 2
    while remaining > goal:
        endpoints = [i for i, js in adjacent.items() if flags[i] and any(flags[j] for j in js)]
        rng.shuffle(endpoints)
        for i in endpoints:
            removed = sum(int(flags[j]) for j in adjacent[i])
            if remaining - removed < goal:
                continue
            dest = [j for j in groups[keys[i]] if not flags[j]
                    and not any(flags[k] and k != i for k in adjacent[j])]
            if dest:
                j = rng.choice(dest)
                order[i], order[j] = order[j], order[i]
                flags[i], flags[j] = False, True
                remaining -= removed
                break
        else:
            break
    if count(d.gal[order], pair) != remaining or sorted(order) != list(range(d.n)):
        raise ValueError("plant reduction or permutation mismatch")
    return remaining, start > 0 and remaining == goal


def fixture(mutation):
    rows = []
    for pg, paragraphs in (("f1r", ["ktkyy", "ty", "k"]), ("f2r", ["oyy"])):
        for para in paragraphs:
            rows.extend(("A", pg, [(g,)], i == 0, False) for i, g in enumerate(para))
    d = original.D("A", rows, {})
    labels = "first second middle middle last first last only first second last".split()
    if [role(d, i) for i in range(d.n)] != labels:
        raise ValueError("paragraph role mismatch")
    for scope in ("type", "page"):
        keys, groups = pools(d, scope)
        totals = np.zeros((2, d.G, d.G))
        for n, choices in enumerate(product(*(permutations(v) for v in groups.values())), 1):
            order = np.arange(d.n)
            for slots, values in zip(groups.values(), choices):
                order[slots] = values
            for j in range(1, d.n):
                if d.page[j] == d.page[j-1]:
                    across = labels[j] in ("first", "only")
                    totals[int(across), d.fg[order[j-1]], d.fg[order[j]]] += 1
        for matrix, pair in zip(totals, edges(d).values()):
            exact = mean(d, keys, groups, pair, mutation == "self")
            if not np.allclose(matrix/n, exact, atol=1e-12, rtol=0):
                raise ValueError("restricted permutation mismatch")
    keys, groups = pools(d, "type")
    result = plant(d, keys, groups, edges(d)["within"], d.order(), Random(636))
    if mutation == "plant":
        result = (count(d.gal, edges(d)["within"]), True)
    if result != (1, True):
        raise ValueError("known plant mismatch")


def test(o, e, null):
    p = (1 + np.count_nonzero(null <= o))/(1 + len(null))
    return p, o < .7 * e and p < .01


def calibrate(name, d, scope):
    rng = Random(636)
    keys, groups = pools(d, scope)
    pairs = edges(d)
    mobility = sum(len(v) for v in groups.values() if len(v) > 1) / d.n
    samples = {k: np.empty(2000, int) for k in pairs}
    for i in range(2000):
        flags = d.gal[draw(d.n, groups, rng)]
        for k, pair in pairs.items():
            samples[k][i] = count(flags, pair)
    fresh = [draw(d.n, groups, rng) for _ in range(20)]
    matrices = {}
    trials = {}
    for k, pair in pairs.items():
        matrices[k] = mean(d, keys, groups, pair)
        e = gallows(d, matrices[k])
        null = samples[k]
        false = hits = complete = 0
        for order in fresh:
            false += test(count(d.gal[order], pair), e, null)[1]
            o, ok = plant(d, keys, groups, pair, order, rng)
            complete += ok
            hits += ok and test(o, e, null)[1]
        passed = hits >= 18 and false <= 1
        trials[k] = (passed, e, null)
        row(name, d.lang, scope, k, f"{mobility:.2%}", f"{e:.3f}", complete, hits, false,
            "pass" if passed else "fail")
    return matrices, trials

def row(*cells):
    print("| " + " | ".join(map(str, cells)) + " |")


def table(title, columns):
    print(f"\n## {title}\n")
    row(*columns.split())
    row(*(["---"] * len(columns.split())))


def report(data, results):
    table("Gallows decisions", "Section Pool Pairs Reading O E O/E p Decision")
    failed = False
    for lg, scope, k in product("AB", ("type", "page"), ("within", "across")):
        trials = [results[name, lg, scope][1][k] for name in data]
        if not all(t[0] for t in trials):
            failed = True
            row(lg, scope, k, "both", "-", "-", "-", "-", "withheld")
            continue
        records = []
        for name, (_, e, null) in zip(data, trials):
            d = data[name][lg]
            o = count(d.gal, edges(d)[k])
            p, hit = test(o, e, null)
            records.append((name, o, e, o/e, p, hit))
        if scope == "page":
            decision = "secondary"
        elif all(r[-1] for r in records):
            decision = "avoidance"
        elif all(.85 <= r[3] <= 1.15 for r in records):
            decision = "position sufficient"
        else:
            decision = "undecided"
        for name, o, e, ratio, p, hit in records:
            row(lg, scope, k, name, o, f"{e:.3f}", f"{ratio:.3f}", f"{p:.5f}", decision)
    table("Fixed directed pairs", "Reading Section Pairs Above Below O Type-E Type-O/E Page-E Page-O/E")
    for name, sections in data.items():
        for lg, d in sections.items():
            saved = json.loads((STORED / f"t586_{lg}.json").read_text())["F"]["all"]["top10"]
            obs = d.counts(*d.pairs(d.order()), "F")
            for k in ("within", "across", "all"):
                for pair in saved:
                    x, y = pair["x"], pair["y"]
                    idx = d.ix[x], d.ix[y]
                    o = obs[k][idx]
                    cells = []
                    for scope in ("type", "page"):
                        m = results[name, lg, scope][0]
                        e = sum(v[idx] for v in m.values()) if k == "all" else m[k][idx]
                        cells.extend([f"{e:.3f}", f"{o/e:.3f}" if e else "-"])
                    row(name, lg, k, x, y, o, *cells)
    return failed


def main(repo, mutation):
    fixture(mutation)
    data = {}
    print("# T636 · Consecutive openings by paragraph role")
    table("Merged roles, moving lower flag", "Reading Section Within-E Across-E")
    for name in ("ZL3b", "IT2a"):
        path = repo / "voynich_20261028/data" / f"{name}-n.txt"
        rows, hdr = lines_from(path), headers(path)
        data[name] = {}
        for lg in "AB":
            d = original.D(lg, rows, hdr)
            data[name][lg] = d
            row(name, lg, *(f"{v:.3f}" for v in baseline(d, name, mutation == "flag")))
    table("Controls out of 20", "Reading Section Pool Pairs Movable E Completed Detected False Status")
    results = {(name, lg, scope): calibrate(name, sections[lg], scope)
               for name, sections in data.items() for lg in "AB" for scope in ("type", "page")}
    if report(data, results):
        raise SystemExit("Calibration failed for one or more cells. Their scores are withheld.")


if __name__ == "__main__":
    main(Path(sys.argv[1]), next((s.split("=")[1] for s in sys.argv if s.startswith("--mutate=")), ""))
