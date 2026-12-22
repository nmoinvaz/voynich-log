"""T945: independent recount of T928's distinct-left-neighbor statistic. Usage: t945_recount.py IVTFF_DIR OUT_DIR"""
import sys, os, csv, itertools, random, collections, math
from fractions import Fraction
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from t945_parse import cells, DEFAULT

COMMON = range(1, 21)
RARE = range(101, 301)
TOP = 300

_cache = {}
def p_none(a, b, N):
    """P(no token of a type with count a stands directly before a token of another type with count b), uniform order of N tokens."""
    key = (min(a, b), max(a, b), N)
    if key in _cache: return _cache[key]
    a, b = key[0], key[1]
    t = Fraction(1); s = t
    for k in range(1, a + 1):
        t = -t * Fraction((a - k + 1) * (b - k + 1), k * (N - k + 1))
        s += t
    _cache[key] = s
    return s

def p_none_self(b, N):
    key = ('s', b, N)
    if key in _cache: return _cache[key]
    t = Fraction(1); s = t
    for k in range(1, b):
        t = -t * Fraction((b - k) * (b - k + 1), k * (N - k + 1))
        s += t
    _cache[key] = s
    return s

def exact_mean(cnt_w, count_hist, N):
    """expected number of distinct left neighbors of a type with count cnt_w (right is the same by symmetry)."""
    e = Fraction(0)
    for a, m in count_hist.items():
        mm = m - (1 if a == cnt_w else 0)
        e += mm * (1 - p_none(a, cnt_w, N))
    e += 1 - p_none_self(cnt_w, N)
    return e

def prepare(words):
    ids = {}
    for w in words:
        if w not in ids: ids[w] = len(ids)
    seq = [ids[w] for w in words]
    cnt = [0] * len(ids); firstpos = [None] * len(ids)
    for i, t in enumerate(seq):
        cnt[t] += 1
        if firstpos[t] is None: firstpos[t] = i
    order = sorted(range(len(ids)), key=lambda t: (-cnt[t], firstpos[t]))
    return seq, cnt, order[:TOP], len(ids)

def distinct_side(seq, T, side):
    """number of distinct neighbors on the given side, per type."""
    if side == 'left': u = {seq[i - 1] * T + seq[i] for i in range(1, len(seq))}
    else: u = {seq[i + 1] * T + seq[i] for i in range(len(seq) - 1)}
    d = [0] * T
    for x in u: d[x % T] += 1
    return d

def band_sum(d, top, band):
    return sum(d[top[r - 1]] for r in band)

def toy_check():
    words = list('aaabbcdd'); N = len(words)
    ids = {w: i for i, w in enumerate(sorted(set(words)))}; seq = [ids[w] for w in words]
    cnt = collections.Counter(seq); tot = collections.Counter(); n = 0
    for p in set(itertools.permutations(seq)):
        n += 1
        for t in range(len(ids)):
            tot[t] += len({p[i - 1] for i in range(1, N) if p[i] == t})
    hist = collections.Counter(cnt.values()); worst = 0
    for t in range(len(ids)):
        ex = exact_mean(cnt[t], hist, N)
        worst = max(worst, abs(float(ex) - tot[t] / n))
    return worst

def run_cell(label, words, rng_seed, nmc=200, np_low=1000):
    seq, cnt, top, T = prepare(words)
    N = len(words)
    hist = collections.Counter(cnt)
    res = {'label': label, 'N': N, 'types': T}
    for side in ('left', 'right'):
        obs = distinct_side(seq, T, side)
        em = {r: float(exact_mean(cnt[top[r - 1]], hist, N)) for r in list(COMMON) + list(RARE)}
        ec, er = sum(em[r] for r in COMMON), sum(em[r] for r in RARE)
        oc, orr = band_sum(obs, top, COMMON), band_sum(obs, top, RARE)
        xc, xr = oc / ec - 1, orr / er - 1
        res[side] = dict(X_common=xc, X_rare=xr, L=xc - xr, obs_common=oc, obs_rare=orr, exp_common=ec, exp_rare=er)
        rng = random.Random(f'945:{label}:{side}')
        lst = list(seq); mc_c = []; mc_r = []; Ls = []
        for i in range(max(nmc, np_low)):
            rng.shuffle(lst)
            d = distinct_side(lst, T, side)
            c_, r_ = band_sum(d, top, COMMON), band_sum(d, top, RARE)
            if i < nmc: mc_c.append(c_); mc_r.append(r_)
            Ls.append(c_ / ec - r_ / er)
        mc_xc = sum(mc_c) / nmc / ec - 1; mc_xr = sum(mc_r) / nmc / er - 1
        res[side].update(mc_X_common=mc_xc, mc_X_rare=mc_xr, mc_L=mc_xc - mc_xr,
                         null_sd_L=(sum((x - sum(Ls) / len(Ls)) ** 2 for x in Ls) / len(Ls)) ** .5, null_mean_L=sum(Ls) / len(Ls),
                         p_low=(1 + sum(1 for x in Ls[:np_low] if x <= res[side]['L'])) / (np_low + 1))
    return res

if __name__ == '__main__':
    d, out, only = sys.argv[1], sys.argv[2], (sys.argv[3] if len(sys.argv) > 3 else None)
    os.makedirs(out, exist_ok=True)
    if only is None:
        w = toy_check(); print('toy brute-force worst abs diff', w); assert w < 1e-12
        open(f'{out}/toy.txt', 'w').write(f'worst abs diff exact vs brute force over 8!/(3!2!2!) arrangements: {w:.3e}\n')
        sys.exit()
    tag, k = only.split('-')
    c = cells(f'{d}/{tag}-n.txt')
    r = run_cell(only, [w for _, _, w in c[k]], only)
    print(only, r['N'], {s: {x: round(r[s][x], 4) for x in ('X_common', 'X_rare', 'L', 'mc_L', 'null_sd_L', 'p_low')} for s in ('left', 'right')}, flush=True)
    import json
    json.dump(r, open(f'{out}/recount_{only}.json', 'w'), indent=1)
