"""T1577: own trait code (standard library only). Candidates are named; calibration picks one."""
import math, random
from collections import Counter


def H(c):
    n = sum(c.values())
    return -sum(v / n * math.log2(v / n) for v in c.values())


def mi(pairs):
    n = len(pairs)
    if n == 0:
        return 0.0
    cx = Counter(p[0] for p in pairs); cy = Counter(p[1] for p in pairs); cxy = Counter(pairs)
    return sum(v / n * math.log2(v * n / (cx[x] * cy[y])) for (x, y), v in cxy.items())


def mi_excess(pairs, nshuf=40, seed=1):
    rng = random.Random(seed)
    obs = mi(pairs)
    ys = [p[1] for p in pairs]
    xs = [p[0] for p in pairs]
    tot = 0.0
    for _ in range(nshuf):
        rng.shuffle(ys)
        tot += mi(list(zip(xs, ys)))
    return obs, obs - tot / nshuf


def pour(stream, lens):
    """stream: list of words; lens: line lengths. Truncates when the stream is exhausted."""
    out, i = [], 0
    for n in lens:
        if i + n > len(stream):
            break
        out.append(stream[i:i + n]); i += n
    return out


def raw_traits(lines, sg):
    """lines: list of word lists; sg: word -> tuple of signs. Returns dict of candidate values."""
    toks = [w for l in lines for w in l]
    r = {}
    r['ntok'] = len(toks)
    r['types10k'] = len(set(toks[:10000]))
    ep = []; wp = []; wi = []
    for l in lines:
        for a, b in zip(l, l[1:]):
            sa, sb = sg(a), sg(b)
            ep.append((sa[-1], sb[0])); wp.append((a, b))
    for w in toks:
        s = sg(w)
        for x, y in zip(s, s[1:]):
            wi.append((x, y))
    eo, ee = mi_excess(ep)
    wo, we = mi_excess(wi, nshuf=10)
    r['edge_obs'], r['edge_exc'] = eo, ee
    r['within_obs'], r['within_exc'] = wo, we
    po, pe = mi_excess(wp)
    r['wp_obs'], r['wp_exc'] = po, pe
    # halves
    hp = []
    for w in toks:
        s = sg(w)
        if len(s) >= 2:
            k = len(s) // 2
            hp.append((s[:k], s[k:]))
    ho, he = mi_excess(hp)
    hw = H(Counter(toks))
    hh = H(Counter(tuple(a) + tuple(b) for a, b in hp)) if hp else 0
    r['half_obs'], r['half_exc'] = ho, he
    r['Hword'], r['Hhalfword'] = hw, hh
    hp2 = []
    for w in toks:
        s = sg(w)
        if len(s) >= 2:
            k = (len(s) + 1) // 2
            hp2.append((s[:k], s[k:]))
    ho2, he2 = mi_excess(hp2)
    r['half2_obs'], r['half2_exc'] = ho2, he2
    # last-sign candidates
    nf = [(sg(a)[-1], b) for l in lines for a, b in zip(l, l[1:])]  # last sign -> next word
    lo, le = mi_excess(nf)
    r['last_to_word_obs'], r['last_to_word_exc'] = lo, le
    nf2 = [(a, sg(b)[0]) for l in lines for a, b in zip(l, l[1:])]  # word -> next first sign
    wo2, we2 = mi_excess(nf2)
    r['word_to_first_obs'], r['word_to_first_exc'] = wo2, we2
    return r


def lean_traits(lines, sg, nshuf=12):
    """Only the five own-definition traits used for pair scoring."""
    toks = [w for l in lines for w in l]
    S = {}
    def S_(w):
        v = S.get(w)
        if v is None:
            v = S[w] = sg(w)
        return v
    ep = []; wp = []; wi = []
    for l in lines:
        for a, b in zip(l, l[1:]):
            ep.append((S_(a)[-1], S_(b)[0])); wp.append((a, b))
    for w in toks:
        s = S_(w)
        wi.extend(zip(s, s[1:]))
    hp = []
    for w in toks:
        s = S_(w)
        if len(s) >= 2:
            k = len(s) // 2
            hp.append((s[:k], s[k:]))
    _, ee = mi_excess(ep, nshuf)
    wo = mi(wi)
    _, pe = mi_excess(wp, nshuf)
    _, he = mi_excess(hp, nshuf)
    return dict(edge=ee, R=ee / wo, halves=he / H(Counter(toks)), wp=pe, types=len(set(toks[:10000])))
