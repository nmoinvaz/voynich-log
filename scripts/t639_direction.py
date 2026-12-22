"""Test the direction and spacing of line openings. See results/t639/plan.md."""
from collections import Counter
from itertools import permutations, product
import json
from pathlib import Path
from random import Random
import sys
from tempfile import TemporaryDirectory

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t636_roles as roles
import t637_openings as gc


def paragraphs(d):
    return np.split(np.arange(d.n), np.flatnonzero(d.pos == 0)[1:])


def designs(d, mutate=""):
    a, b = roles.edges(d)["within"]
    pairs = [(a, b, np.ones(len(a))), (b, a, np.ones(len(a)))]
    own = [p for p in paragraphs(d) if len(p) >= 4]
    labels = [roles.role(d, i) for i in range(d.n)]
    by_lag = []
    for step in (1, 2):
        i = np.concatenate([p[:-step] for p in own])
        j = i + step
        keys = [(labels[x], labels[y]) for x, y in zip(i, j)]
        by_lag.append((i, j, keys, Counter(keys)))
    common = by_lag[0][-1] & by_lag[1][-1]
    for i, j, keys, counts in by_lag:
        w = np.array([common[k] / counts[k] for k in keys])
        keep = w > 0
        if mutate == "weight":
            w[keep] = 1
        pairs.append((i[keep], j[keep], w[keep]))
    return pairs


def expected(fg, xy, pools, pairs, mutate=""):
    # Count possible donors per slot. Two slots in one pool cannot share a donor.
    keys, groups = pools
    group_id = {k: i for i, k in enumerate(groups)}
    ids = np.array([group_id[k] for k in keys])
    n = np.bincount(ids)[ids]
    x, y = (np.bincount(ids, weights=fg == g)[ids] for g in xy)
    means = []
    for i, j, w in pairs:
        same = (ids[i] == ids[j]) & (mutate != "self")
        means.append(np.sum(w * x[i] * y[j] / (n[i] * (n[j]-same))))
    return np.array(means)


def counts(fg, xy, pairs):
    x, y = (fg == g for g in xy)
    return np.stack([np.sum(w * (x[..., i] & y[..., j]), axis=-1) for i, j, w in pairs], axis=-1)


def contrasts(c, e):
    if np.any(e <= 0):
        raise ValueError("zero expectation")
    with np.errstate(divide="ignore", invalid="ignore"):
        v = np.log(c / e)
        diff = v[..., ::2] - v[..., 1::2]
    return np.where(np.isnan(diff), 0, diff)


def score(c, e, null):
    r = contrasts(c, e)
    p = (1 + np.sum(null >= r - 1e-12, axis=0)) / (1 + len(null))
    return r, p, (r > 0) & (p < .01)


def shuffle(d, pools, rng):
    keys, groups = pools
    orders = np.array([roles.draw(d.n, groups, rng) for _ in range(2000)], dtype=np.int32)
    ids = {k: i for i, k in enumerate(groups)}
    bins = np.array([ids[k] for k in keys])
    if not np.all(bins[orders] == bins):
        raise ValueError("shuffle broke pool membership")
    return orders


def fixture(mutate):
    rows = []
    for para in ["oyqtcd", "qctqo"]:
        rows.extend(("A", "f1r", [("ch" if g == "c" else g,)], i == 0, False)
                    for i, g in enumerate(para))
    d = roles.original.D("A", rows, {})
    xy = d.ix["q"], d.ix["ch"]
    pairs = designs(d, mutate)
    pools = roles.pools(d, "page")
    # For lengths 6 and 5, shared role-pair counts are 2, 1, 2 in each lag.
    manual = [[(i, i+1, 1) for i in range(10) if i != 5]]
    manual.append([(j, i, 1) for i, j, _ in manual[0]])
    manual.append([(1, 2, 1), (2, 3, 1/3), (3, 4, 1/3), (4, 5, 1),
                   (7, 8, 1), (8, 9, 1/3), (9, 10, 1)])
    manual.append([(1, 3, 1), (2, 4, 1), (3, 5, 1), (7, 9, 1), (8, 10, 1)])
    total = np.zeros(4)
    for k, blocks in enumerate(product(*(permutations(v) for v in pools[1].values())), 1):
        order = np.arange(d.n)
        for ids, perm in zip(pools[1].values(), blocks):
            order[ids] = perm
        fg = d.fg[order]
        direct = [sum(w for i, j, w in edges if (fg[i], fg[j]) == xy) for edges in manual]
        if not np.allclose(counts(fg, xy, pairs), direct, atol=1e-12, rtol=0):
            raise ValueError("weighted toy counts differ")
        total += direct
    if not np.allclose(expected(d.fg, xy, pools, pairs, mutate), total/k, atol=1e-12, rtol=0):
        raise ValueError("toy expectation differs")
    c = np.array([2, 1, 1, 0])
    null = np.zeros((2000, 2))
    null[:19] = [np.log(2), np.inf]
    if mutate == "tail":
        null[19] = [np.log(2), np.inf]
    if not score(c, np.ones(4), null)[2].all():
        raise ValueError("plus-one tail check failed")


def plant(fg, xy, pools, forward, target, rng):
    x, y = xy
    keys, groups = pools
    a, b, _ = forward
    fg = fg.copy()
    hits = int(np.sum((fg[a] == x) & (fg[b] == y)))
    while hits != target:
        direction = 1 if hits < target else -1
        candidates = list(b[(fg[a] == x) & ((fg[b] != y) if direction == 1 else (fg[b] == y))])
        rng.shuffle(candidates)
        for i in candidates:
            donors = [j for j in groups[keys[i]] if (fg[j] == y) == (direction == 1)]
            rng.shuffle(donors)
            for j in donors:
                fg[i], fg[j] = fg[j], fg[i]
                after = int(np.sum((fg[a] == x) & (fg[b] == y)))
                if after == hits + direction:
                    hits = after
                    break
                fg[i], fg[j] = fg[j], fg[i]
            else:
                continue
            break
        else:
            return None
    return fg


def cluster(fg, xy, paras, forward, target, rng):
    x, y = xy
    a, b, _ = forward
    selected = np.flatnonzero((fg == x) | (fg == y)).tolist()
    other = np.flatnonzero((fg != x) & (fg != y)).tolist()
    parts = list(paras)
    for _ in range(2000):
        rng.shuffle(parts)
        rng.shuffle(selected)
        budget = int(rng.random() * len(selected))
        chosen, rest = [], []
        for part in parts:
            if len(part) <= budget:
                chosen.extend(part)
                budget -= len(part)
            else:
                rest.extend(part)
        if not chosen:
            continue
        remain = other + selected[len(chosen):]
        rng.shuffle(remain)
        out = np.empty_like(fg)
        out[chosen] = fg[selected[:len(chosen)]]
        out[rest] = fg[remain]
        if np.sum((out[a] == x) & (out[b] == y)) == target:
            return out
    return None

def row(*v):
    print("| " + " | ".join(map(str, v)) + " |")


def table(title, cols):
    print(f"\n## {title}\n")
    row(*cols.split())
    row(*(["---"] * len(cols.split())))


def calibrate(name, d):
    rng = Random(639)
    pools = roles.pools(d, "page")
    pairs = designs(d)
    xy = d.ix["q"], d.ix["ch"]
    orders = shuffle(d, pools, rng)
    e = expected(d.fg, xy, pools, pairs)
    target = round(2*e[0])
    null = contrasts(counts(d.fg[orders], xy, pairs), e)
    paras = paragraphs(d)
    trials = [d.fg[roles.draw(d.n, pools[1], rng)] for _ in range(20)]
    passed = True
    for label in ("ordered", "cluster"):
        done = both = 0
        individual = np.zeros(2, int)
        for fg in trials:
            if label == "ordered":
                text = plant(fg, xy, pools, pairs[0], target, rng)
                ref, dist = e, null
            else:
                text = cluster(fg, xy, paras, pairs[0], target, rng)
                if text is not None:
                    ref = expected(text, xy, pools, pairs)
                    if np.any(ref <= 0):
                        continue
                    dist = contrasts(counts(text[orders], xy, pairs), ref)
            if text is None:
                continue
            c = counts(text, xy, pairs)
            if c[0] != target or not np.array_equal(np.sort(fg), np.sort(text)):
                raise ValueError("control target or inventory changed")
            if label == "ordered" and not np.array_equal(expected(text, xy, pools, pairs), e):
                raise ValueError("ordered plant changed margins")
            hit = score(c, ref, dist)[2]
            done += 1
            individual += hit
            both += int(hit.all())
        ok = (both >= 18 if label == "ordered" else done == 20 and both <= 1)
        passed &= ok
        row(name, d.lang, label, f"{e[0]:.3f}", target, done, *individual, both, "pass" if ok else "fail")
    return passed


def measure(name, d, scope):
    pools = roles.pools(d, scope)
    pairs = designs(d)
    orders = shuffle(d, pools, Random(639))
    saved = json.loads((roles.STORED / f"t586_{d.lang}.json").read_text())["F"]["all"]["top10"]
    decision = None
    for entry in saved:
        x, y = entry["x"], entry["y"]
        xy = d.ix[x], d.ix[y]
        e = expected(d.fg, xy, pools, pairs)
        if np.any(e <= 0):
            row(name, d.lang, scope, x, y, "-", "-", "-", "-")
            continue
        c = counts(d.fg, xy, pairs)
        null = contrasts(counts(d.fg[orders], xy, pairs), e)
        r, p, hit = score(c, e, null)
        row(name, d.lang, scope, x, y, f"{r[0]:.4f}", f"{p[0]:.5f}", f"{r[1]:.4f}", f"{p[1]:.5f}")
        if (x, y) == ("q", "ch"):
            decision = int(hit.all()), int((p >= .05).all())
    return decision


def load(path):
    rows, hdr = roles.lines_from(path), roles.headers(path)
    return [roles.original.D(lg, rows, hdr) for lg in "AB"]


def main(repo, dl, mutation):
    fixture(mutation)
    data = {name: load(repo / "voynich_20261028/data" / f"{name}-n.txt") for name in ("ZL3b", "IT2a")}
    print("# T639 · Direction and distance controls")
    table("Calibration out of 20", "Reading Section Plant Page-E Target Completed R1 R2 Both Status")
    passed = [calibrate(name, d) for name, sections in data.items() for d in sections]
    if not all(passed):
        print("\nCalibration failed. Manuscript contrasts withheld.")
        raise SystemExit("Insufficient calibration for the joint decision")
    gc.shares.old.vx.setup(repo, dl)
    with TemporaryDirectory(dir=roles.STORED.parent / "t639") as folder:
        path = Path(folder) / "GC-eva.txt"
        gc.iv.render(dl / "ivtff/GC2a-n.txt", gc.mapping.tables()["GC"], path)
        data["GC2a"] = load(path)
    table("Directed contrasts", "Reading Section Pool Upper Lower R1 p1 R2 p2")
    primary = []
    for name, sections in data.items():
        for d, scope in product(sections, ("page", "type")):
            call = measure(name, d, scope)
            if scope == "page" and name != "GC2a":
                primary.append(call)
    if all(c[0] for c in primary):
        print("\nOrdered.")
    elif all(c[1] for c in primary):
        print("\nClustering.")
    else:
        print("\nMixed.")


if __name__ == "__main__":
    mutation = next((arg.split("=")[1] for arg in sys.argv if arg.startswith("--mutate=")), "")
    main(Path(sys.argv[1]), Path(sys.argv[4]), mutation)
