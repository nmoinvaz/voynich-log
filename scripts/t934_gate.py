"""Test the paragraph-start null from unordered interior lengths."""
from bisect import bisect_right
from collections import Counter
from hashlib import sha256
from itertools import accumulate, permutations
from math import comb
from pathlib import Path
from random import Random
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t784_pairsize as loader
from t824_gate import require, table

OUT = HERE.parent / "results/t934"
PILOT = {
    "ZL3b": (48, 40, 264, 148, "536b0e91f79e96cb86c7c993352697ef0d01ac43d05ba604d0c4aef0a115070b"),
    "IT2a": (56, 43, 281, 158, "7148c434b28469a1d4f800fa9afedfbc9cad6e3a7b11c44ea42fea9f174c6b0d"),
}


def save(name, header, rows, verify=False):
    data = table(header, rows)
    path = OUT / (name + ".csv")
    if verify or "--verify" in sys.argv:
        require(path.read_bytes() == data, "replay " + name)
    else:
        path.write_bytes(data)


def sample(name):
    rows = loader.load(Path(sys.argv[4]) / "ivtff" / loader.FILE[name])
    return sorted((p, q, seq) for p, h, seq, q in rows
                  if h[0] in set("12345") and h[1] in ("A", "B") and len(seq) >= 4)


def margin(seq):
    return seq[0] % 2, len(seq)-2, sum(x % 2 for x in seq[1:-1])


def count(seq, mutate=False):
    # The j-th cumulative length precedes start j+1.
    return sum(n % 2 == 0 for n in list(accumulate(seq))[1:-1 if mutate else -2])


def law(first, m, odd):
    states = Counter({(0, 0): 1})
    for i in range(1, m+1):
        new = Counter()
        for (used, x), ways in states.items():
            for parity in (0, 1):
                k = used + parity
                if k <= odd and i-k <= m-odd:
                    new[k, x + (i < m and (first+k) % 2 == 0)] += ways
        states = new
    weights = Counter({x: w for (_, x), w in states.items()})
    require(sum(weights.values()) == comb(m, odd), "parity arrangements")
    return weights


def allocations(n, gaps):
    return comb(n+gaps-1, n) if gaps else int(n == 0)


def gap_law(first, m, odd):
    # Odd lengths flip parity. Even lengths can occupy any of the intervening gaps.
    good = sum((first+j) % 2 == 0 for j in range(odd+1))
    flips = good - int(first == 0)
    last = int((first+odd) % 2 == 0)
    weights = Counter()
    for k in range(m-odd+1):
        ways = allocations(k, good) * allocations(m-odd-k, odd+1-good)
        if ways:
            weights[flips + k - last] += ways
    return weights


def combine(laws):
    w = Counter({0: 1})
    for page in laws:
        new = Counter()
        for x, n in w.items():
            for y, k in page.items():
                new[x+y] += n*k
        w = new
    return w


def cutoff(w):
    tail = 0
    total = sum(w.values())
    for x in sorted(w, reverse=True):
        tail += w[x]
        if 20*tail > total:
            return x+1


def fixture(mutate):
    for seq in ([2, 2, 2, 4], [1, 2, 4, 3], [1, 1, 2, 1, 3, 4], [2, 1, 4, 3, 4, 1]):
        brute = Counter()
        for perm in permutations(seq[1:-1]):
            trial = [seq[0], *perm, seq[-1]]
            ref = sum(sum(trial[:j]) % 2 == 0 for j in range(2, len(trial)-1))
            require(count(trial, mutate) == ref, "start index")
            brute[ref] += 1
        w = law(*margin(seq))
        require(w == gap_law(*margin(seq)), "toy gap count")
        require(all(w[x]*sum(brute.values()) == brute[x]*sum(w.values())
                    for x in set(w) | set(brute)), "toy permutations")
    require(combine([{0: 1, 1: 2}, {0: 2, 1: 1}]) == {0: 2, 1: 5, 2: 2}, "sum")
    require(cutoff({0: 95, 1: 5}) == 1 and cutoff({0: 94, 1: 6}) == 2, "inclusive tail")


def gate(verify=False):
    fixture("--mutate=index" in sys.argv)
    try:
        fixture(True)
    except ValueError as exc:
        require(str(exc) == "start index", "wrong mutation failure")
    else:
        raise ValueError("index mutation survived")
    rng = Random(934)
    margins, trials, checks = [], [], []
    for name, expected in PILOT.items():
        rows = [(p, *margin(seq)) for p, _, seq in sample(name)]
        digest = sha256(repr(rows).encode()).hexdigest()
        require(len({r[0] for r in rows}) == len(rows) and digest == expected[-1], name+" margins")
        laws = []
        for p, a, m, k in rows:
            page = law(a, m, k)
            require(page == gap_law(a, m, k), "page law " + p)
            margins.append((name, p, a, m, k, m-1, int(len(page) > 1)))
            laws.append(page)
        w = combine(laws)
        cut = cutoff(w)
        info = len(rows), sum(len(v) > 1 for v in laws), sum(m-1 for _, _, m, _ in rows), cut
        require(info == expected[:-1], name+" pilot")
        xs = sorted(w)
        for arm in ("null", "plant"):
            cdf = list(accumulate(w[x] if arm == "null" else w[x]*3**x*2**(xs[-1]-x) for x in xs))
            total = cdf[-1]
            hits = total - cdf[bisect_right(xs, cut-1)-1]
            calls = 0
            for rep in range(1, 201):
                x = xs[bisect_right(cdf, rng.randrange(total))]
                calls += x >= cut
                trials.append((name, arm, rep, x, int(x >= cut)))
            passed = (20*hits <= total and calls <= 16 if arm == "null"
                      else 5*hits >= 4*total and calls >= 160)
            checks.append((name, arm, *info, f"{hits/total:.10f}", calls, int(passed)))
    save("margins", "reading page first_parity interior odd starts variable", margins, verify)
    save("trials", "reading arm trial synthetic_X call", trials, verify)
    save("gate", "reading arm pages variable starts cut probability calls passed", checks, verify)
    for row in checks:
        print(*row)
    require(all(r[-1] for r in checks), "control-failed")


if __name__ == "__main__":
    gate()
