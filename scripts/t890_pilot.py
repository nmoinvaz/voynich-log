"""Margins and plants only: never reads where a p/f, t or k word sits after the opening word."""
import random
import re
import sys
from collections import Counter
from functools import lru_cache
from pathlib import Path

LOCUS = re.compile(r"^<(f\d+[rv]\d?)\.(\d+),.P.>\s*(.*)$")
BINS = 5


def words_of(text):
    text = text.replace("<->", ".").replace("<~>", ".")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^\]:]*)(?::[^\]]*)?\]", r"\1", text)
    text = text.replace("{", "").replace("}", "")
    return [w for w in re.split(r"[.,\s]+", text) if w]


def margins(path, mark):
    out = []
    for raw in Path(path).read_text(encoding="ascii").splitlines():
        m = LOCUS.match(raw)
        if not m or "<%>" not in m[3]:
            continue
        slots = words_of(m[3])[1:]
        k = sum(mark(w) for w in slots)
        if len(slots) >= 3 and k >= 1:
            out.append((len(slots), k))
    return out


def bin_of(i, n):
    return int((i + 0.5) * BINS / n)


@lru_cache(maxsize=None)
def inclusion(n, k, weights):
    x = [weights[bin_of(i, n)] for i in range(n)]
    pre = [[1.0] + [0.0] * k]
    for v in x:
        p = pre[-1]
        pre.append([p[0]] + [p[j] + v * p[j - 1] for j in range(1, k + 1)])
    suf = [[1.0] + [0.0] * k]
    for v in reversed(x):
        p = suf[-1]
        suf.append([p[0]] + [p[j] + v * p[j - 1] for j in range(1, k + 1)])
    suf.reverse()
    z = pre[n][k]
    return [x[i] * sum(pre[i][a] * suf[i + 1][k - 1 - a] for a in range(k)) / z for i in range(n)]


def fit(lines, obs):
    w = (1.0,) * BINS
    for _ in range(40):
        exp = [0.0] * BINS
        for (n, k), count in Counter(lines).items():
            for i, p in enumerate(inclusion(n, k, w)):
                exp[bin_of(i, n)] += count * p
        new = [w[b] * obs[b] / exp[b] for b in range(BINS)]
        scale = BINS / sum(new)
        new = tuple(v * scale for v in new)
        done = max(abs(a - b) for a, b in zip(new, w)) < 1e-4
        w = new
        if done:
            break
    inclusion.cache_clear()
    return w


@lru_cache(maxsize=None)
def pair_dist(n, k, weights):
    states = {(0, 0, 0): 1.0}
    for i in range(n):
        v = weights[bin_of(i, n)]
        nxt = Counter()
        for (c, last, a), p in states.items():
            nxt[c, 0, a] += p
            if c < k:
                nxt[c + 1, 1, a + last] += p * v
        states = nxt
    total = Counter()
    for (c, _, a), p in states.items():
        if c == k:
            total[a] += p
    z = sum(total.values())
    return tuple((a, p / z) for a, p in sorted(total.items()))


def null(lines, weights):
    dist = [1.0]
    for n, k in lines:
        d = pair_dist(n, k, weights)
        new = [0.0] * (len(dist) + d[-1][0])
        for a, p in enumerate(dist):
            for b, q in d:
                new[a + b] += p * q
        dist = new
    mean = sum(a * p for a, p in enumerate(dist))
    var = sum((a - mean) ** 2 * p for a, p in enumerate(dist))
    return dist, mean, var ** 0.5


def draw(rng, n, k, weights, paired):
    free = list(range(n))
    chosen = []
    if paired and k >= 2:
        w = [weights[bin_of(i, n)] * weights[bin_of(i + 1, n)] for i in range(n - 1)]
        i = rng.choices(range(n - 1), w)[0]
        chosen = [i, i + 1]
        free = [j for j in free if j not in chosen]
    while len(chosen) < k:
        j = rng.choices(free, [weights[bin_of(i, n)] for i in free])[0]
        chosen.append(j)
        free.remove(j)
    return chosen


def call(lines, rng, profile, q):
    """(O/E, upper-tail p, 95% upper bound of O/E) of one synthetic book."""
    obs = [0.0] * BINS
    a = 0
    for n, k in lines:
        pos = set(draw(rng, n, k, profile, rng.random() < q))
        for i in pos:
            obs[bin_of(i, n)] += 1
        a += sum(i + 1 in pos for i in pos)
    w = fit(lines, obs)
    dist, mean, sd = null(lines, w)
    pair_dist.cache_clear()
    return a / mean, sum(dist[a:]), (a + 1.645 * sd) / mean


def verdict(pf, t):
    """pf, t: one (O/E, p, upper) per transcription."""
    if all(r >= 1.15 and q <= .01 for r, q, _ in pf):
        if all(rt - 1 < (r - 1) / 2 for (r, _, _), (rt, _, _) in zip(pf, t)):
            return "supported"
        return "explained-by-control"
    if all(u < 1.12 for *_, u in pf):
        return "refuted"
    return "undecided"


def main():
    draws = int(sys.argv[1])
    data = Path("/Users/nathan/Source/voynich-log/dl/ivtff")
    books = [(margins(data / f, lambda w: bool(re.search("[pf]", w))),
              margins(data / f, lambda w: "t" in w and not re.search("[pf]", w)))
             for f in ("ZL3b-n.txt", "IT2a-n.txt")]
    flat = (1.0,) * BINS
    peaked = (0.6, 1.0, 1.2, 1.6, 0.6)
    for tag, profile, q, qt in (("flat null", flat, 0, 0), ("peaked null", peaked, 0, 0),
                                ("pf q.25", peaked, .25, 0), ("pf q.35", peaked, .35, 0),
                                ("pf q.40", peaked, .40, 0), ("pf q.50", peaked, .50, 0),
                                ("both q.40", peaked, .40, .40)):
        rng = random.Random(tag)
        got, oe, oet = Counter(), [], []
        for _ in range(draws):
            pf = [call(b[0], rng, profile, q) for b in books]
            t = [call(b[1], rng, profile, qt) for b in books]
            got[verdict(pf, t)] += 1
            oe.append(pf[0][0])
            oet.append(t[0][0])
        print(f"{tag:12s} median O/E p/f {sorted(oe)[draws // 2]:.3f} t {sorted(oet)[draws // 2]:.3f}  {dict(got)}", flush=True)


main()
