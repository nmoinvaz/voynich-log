"""Count and sample middle-line arrangements conditional on paragraph inventories."""
from collections import Counter
from functools import lru_cache
from itertools import permutations, product
from random import Random
import sys


def edge(a, b):
    return int(a == "q" and b == "c"), int(a == "c" and b == "q")


def tally(line):
    counts = Counter(zip(line, line[1:]))
    return counts["q", "c"], counts["c", "q"]


def plus(x, y):
    return x[0]+y[0], x[1]+y[1]


@lru_cache(None)
def suffix(prev, left, end):
    if not sum(left):
        return {edge(prev, end): 1}
    counts = Counter()
    for symbol, rest in steps(left):
        add = edge(prev, symbol)
        for key, n in suffix(symbol, rest, end).items():
            counts[plus(add, key)] += n
    return dict(counts)


def steps(left):
    for i, symbol in enumerate("qco"):
        if left[i]:
            yield symbol, left[:i] + (left[i]-1,) + left[i+1:]


def inventory(p):
    return tuple(p[2:-1].count(g) for g in "qco")


def distribution(p):
    if len(p) < 5:
        return {tally(p): 1}
    fixed = edge(*p[:2])
    return {plus(fixed, k): n for k, n in suffix(p[1], inventory(p), p[-1]).items()}


def convolve(a, b):
    out = Counter()
    for k, n in a.items():
        for j, m in b.items():
            out[plus(k, j)] += n*m
    return dict(out)


def joint(paras):
    out = {(0, 0): 1}
    for p in paras:
        dist = distribution(p)
        if dist != {(0, 0): 1}:
            out = convolve(out, dist)
    return out


def choose(options, rng):
    ticket = rng.randrange(sum(n for _, n in options))
    for k, n in options:
        if ticket < n:
            return k
        ticket -= n
    raise ValueError("no conditional arrangements")


def count_mode(pair, mode):
    return pair[0] if mode == "forward" else sum(pair)


def conditional_tables(paras, mode):
    tail = [{0: 1}]
    for p in reversed(paras):
        counts = Counter()
        for key, n in distribution(p).items():
            for j, m in tail[-1].items():
                counts[count_mode(key, mode)+j] += n*m
        tail.append(dict(counts))
    return tail[::-1]


def realize(p, pair, rng):
    if len(p) < 5:
        return p
    prefix = p[:2]
    fixed = edge(*prefix)
    f, r = pair[0]-fixed[0], pair[1]-fixed[1]
    left = inventory(p)
    while sum(left):
        options = []
        for symbol, rest in steps(left):
            a, b = edge(prefix[-1], symbol)
            n = suffix(symbol, rest, p[-1]).get((f-a, r-b), 0)
            if n:
                options.append(((symbol, rest, f-a, r-b), n))
        (symbol, left, f, r) = choose(options, rng)
        prefix += symbol
    return prefix + p[-1]


def condition(paras, mode, target, tables, rng):
    result = []
    for i, p in enumerate(paras):
        opts = [(k, n*tables[i+1].get(target-count_mode(k, mode), 0))
                for k, n in distribution(p).items()]
        key = choose(opts, rng)
        target -= count_mode(key, mode)
        result.append(realize(p, key, rng))
    if target != 0:
        raise ValueError("conditional total missed")
    return result


def totals(paras):
    f = r = 0
    for p in paras:
        x, y = tally(p)
        f, r = f+x, r+y
    return f, r


def target(dist):
    n = sum(dist.values())
    num = sum(f*m for (f, r), m in dist.items())
    goal = (4*num+n)//(2*n)
    return num/n, goal, max(f for f, r in dist if f <= goal)


def demo(mutate=""):
    rng = Random(643)
    for paras in (["q", "qc", "oqc", "oocc", "ooqoo", "ooqcoo", "qocqqco"],
                  ["ooqcooo"]*3, ["oqcoc", "qcqcc", "ocqqc"]):
        direct = Counter()
        opts = [[p] if len(p) < 5 else [p[:2]+''.join(s)+p[-1] for s in set(permutations(p[2:-1]))]
                for p in paras]
        for parts in product(*opts):
            direct[sum(p.count("qc") for p in parts), sum(p.count("cq") for p in parts)] += 1
        if mutate == "reverse":
            direct[0, 1] += 1
        dist = joint(paras)
        if dist != direct:
            raise ValueError("synthetic enumeration mismatch")
        mean, goal, feasible = target(dist)
        forward = conditional_tables(paras, "forward")
        neighbor = conditional_tables(paras, "neighbor")
        for _ in range(20):
            ordered = condition(paras, "forward", feasible, forward, rng)
            n = sum(totals(ordered))
            other = condition(paras, "neighbor", n, neighbor, rng)
            if mutate == "neighbors":
                n += 1
            if totals(ordered)[0] != feasible or sum(totals(other)) != n:
                raise ValueError("synthetic planting mismatch")
        print(f"Mean {mean:.3f}, rounded double {goal}, maximum {max(k[0] for k in dist)}, planted {feasible}")


if __name__ == "__main__":
    demo(next((s.split("=")[1] for s in sys.argv if s.startswith("--mutate=")), ""))
