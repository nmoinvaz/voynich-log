"""T1774: the statistic of scripts/t1774_explore.py at dc1e8060, one text at a time.
mi, entropy and u are copied unchanged. measure() holds the body of report() and returns the values."""
import collections, math, random, re, statistics as st

N, REPS = 1500, 40
STAT_SEEDS = (1774, 1775, 1776, 1777, 1778)
EVA = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")

def mi(pairs):
    n = len(pairs); cx = collections.Counter(x for x, _ in pairs); cy = collections.Counter(y for _, y in pairs)
    return sum(c / n * math.log2(c * n / (cx[x] * cy[y])) for (x, y), c in collections.Counter(pairs).items())

def entropy(values):
    n = len(values); return -sum(c / n * math.log2(c / n) for c in collections.Counter(values).values())

def u(pairs, rng):
    """Shuffle-corrected MI over H(Y), mean of REPS draws of N pairs."""
    out = []
    for _ in range(REPS):
        s = rng.sample(pairs, N); xs = [x for x, _ in s]; ys = [y for _, y in s]
        if entropy(ys) == 0: continue
        sh = ys[:]; rng.shuffle(sh)
        out.append((mi(s) - mi(list(zip(xs, sh)))) / entropy(ys))
    return sum(out) / len(out) if out else None

def measure(lines, seed):
    """lines: lists of words, each a sequence of glyphs. A fresh generator per text and seed."""
    rng = random.Random(seed)
    by = collections.defaultdict(list)
    for line in lines:
        by[None] += [(a[-1], b[0]) for a, b in zip(line, line[1:])]
        for w in line:
            for i in range(1, len(w) - 1): by[w[i]].append((w[i - 1], w[i + 1]))
    vals = {m: u(p, rng) for m, p in by.items() if len(p) >= N}
    space = vals.pop(None, None); g = sorted(v for v in vals.values() if v is not None)
    lens = [len(w) for line in lines for w in line]
    scored = space is not None and bool(g)
    return dict(u_space=space, eligible=len(g), below=sum(v < space for v in g) if scored else None,
                S=sum(v < space for v in g) / len(g) if scored else None, median_glyph_u=g[len(g) // 2] if g else None,
                cv=st.pstdev(lens) / st.mean(lens), words=len(lens), space_pairs=len(by[None]))

def nine(words):
    return [words[i:i + 9] for i in range(0, len(words), 9)]
