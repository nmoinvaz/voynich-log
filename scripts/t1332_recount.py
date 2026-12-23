"""T1332: independent recount of T708's mid-line vertical and opener tables.

usage: python3 -I -B t1332_recount.py DATA_DIR OUT_DIR READING CONV [DRAWS]
READING is ZL3b-n or IT2a-n. CONV names a convention set in CONVS.
Writes OUT_DIR/recount_<READING>_<CONV>.json (sorted keys, no timestamps).
"""
import json
import math
import os
import random
import sys
from collections import Counter, defaultdict
from itertools import chain
from operator import add

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1332_lib as L  # noqa: E402

CONVS = {
    'first': dict(types=None, gap='any', opmode='a', slots='orig', gap_ok=True),
    'final': dict(code=True, opmode='c', slots='orig', gap_ok=True),
}
if os.environ.get('T1332_EXTRA'):
    exec(open(os.environ['T1332_EXTRA']).read())


def main():
    data, out, reading, conv = sys.argv[1:5]
    draws = int(sys.argv[5]) if len(sys.argv) > 5 else 10000
    listjson = sys.argv[6] if len(sys.argv) > 6 else None
    cv = CONVS[conv]
    path = os.path.join(data, 'ivtff', reading + '.txt')
    if cv.get('code'):
        rows = L.parse_code(path)
        pages = L.build_paras(rows)
    else:
        pages = L.parse(path, cv['types'])
    res = dict(reading=reading, conv=conv, cv={k: str(v) for k, v in cv.items()})
    sec_of = {p['name']: p['lang'] for p in pages}
    res['pages_ab'] = len(pages)
    res['pages_with_para'] = sum(1 for p in pages if p['paras'])

    # ---- opener table
    oobs, oexp = L.opener_tables(pages, cv['opmode'], cv['gap_ok'], cv['slots'])
    # ---- vertical pairs and mid-line null
    vp = L.vertical_code(rows) if cv.get('code') else L.vertical_pairs(pages, cv['gap'])
    res['n_pairs'] = len(vp)
    res['n_pairs_sec'] = dict(Counter(p[1] for p in vp))
    cells, mexp = L.mid_expected(vp)
    res['n_cells'] = len(cells)
    res['n_pages_pairs'] = len(set(p[0] for p in vp))
    mobs = defaultdict(Counter)
    for pg, sec, u, l, cell in vp:
        mobs[pg][(u, l)] += 1

    def total(pagelist, per):
        t = defaultdict(float)
        for pg in pagelist:
            for k, v in per.get(pg, {}).items():
                t[k] += v
        return t

    names = [p['name'] for p in pages]
    secs = {'AB': names, 'A': [n for n in names if sec_of[n] == 'A'],
            'B': [n for n in names if sec_of[n] == 'B']}
    tabs = {}
    for s, pl in secs.items():
        tabs[s] = dict(oo=total(pl, oobs), oe=total(pl, oexp), mo=total(pl, mobs), me=total(pl, mexp))
    res['tables'] = {s: {k: {'%s>%s' % ab: v for ab, v in t.items()} for k, t in d.items()}
                     for s, d in tabs.items()}
    res['mi'] = {s: dict(open=L.mi({k: v for k, v in tabs[s]['oo'].items() if v}),
                         mid=L.mi({k: v for k, v in tabs[s]['mo'].items() if v}))
                 for s in secs}

    # ---- eligibility and rho
    allpairs = [(a, b) for a in L.CLASSES for b in L.CLASSES]

    def elig(s):
        d = tabs[s]
        e = [p for p in allpairs if d['oe'].get(p, 0) >= 5]
        m = [p for p in allpairs if d['me'].get(p, 0) >= 5]
        return e, m

    e_ab, m_ab = elig('AB')
    res['elig'] = dict(opener=len([p for p in e_ab if p[0] != p[1]]),
                       mid=len(m_ab), mid_diff=len([p for p in m_ab if p[0] != p[1]]))
    both = {}
    for s in secs:
        e, m = elig(s)
        es = set(p for p in e if p[0] != p[1])
        both[s] = [p for p in allpairs if p in es and p in set(m) and p[0] != p[1]]
    same_ab = [p for p in allpairs if p[0] == p[1] and p in set(e_ab) and p in set(m_ab)]
    if listjson:
        zt = json.load(open(listjson))['tables']['AB']
        ze = set(tuple(k.split('>')) for k, v in zt['oe'].items() if v >= 5)
        zm = set(tuple(k.split('>')) for k, v in zt['me'].items() if v >= 5)
        both['AB'] = [p for p in allpairs if p in ze and p in zm and p[0] != p[1]]
        same_ab = [p for p in allpairs if p[0] == p[1] and p in ze and p in zm]
        res['elig_from'] = listjson
    res['elig']['shared'] = len(both['AB'])
    res['elig']['same_shared'] = len(same_ab)
    res['elig']['shared_A'] = len(both['A'])
    res['elig']['shared_B'] = len(both['B'])
    # reference list: ZL eligibility, applied to this reading when READING differs
    sets = {'primary': ('AB', both['AB']), 'kept': ('AB', both['AB'] + same_ab),
            'A': ('A', both['A']), 'B': ('B', both['B'])}

    def rho_of(vec):
        ox, ex, om, em = vec
        xs = [(a / b if b else 0.0) for a, b in zip(ox, ex)]
        ys = [(a / b if b else 0.0) for a, b in zip(om, em)]
        return L.spearman(xs, ys)

    res['rho'] = {}
    res['boot'] = {}
    rng = random.Random(1332)
    for name, (s, plist) in sets.items():
        d = tabs[s]
        vec = ([d['oo'].get(p, 0) for p in plist], [d['oe'].get(p, 0.0) for p in plist],
               [d['mo'].get(p, 0) for p in plist], [d['me'].get(p, 0.0) for p in plist])
        res['rho'][name] = dict(n=len(plist), rho=rho_of(vec))
        # page bootstrap
        pl = secs[s]
        sparse = {}
        for pg in pl:
            ent = []
            for j, p in enumerate(plist):
                a, b = oobs[pg].get(p, 0), oexp[pg].get(p, 0.0)
                c, e2 = mobs[pg].get(p, 0), mexp[pg].get(p, 0.0)
                if a or b or c or e2:
                    ent.append((j, a, b, c, e2))
            sparse[pg] = ent
        K = len(plist)

        def boot(seed, B=2000):
            r = random.Random(seed)
            vals = []
            for _ in range(B):
                w = Counter(r.choices(pl, k=len(pl)))
                ox = [0] * K
                ex = [0.0] * K
                om = [0] * K
                em = [0.0] * K
                for pg, c in w.items():
                    for j, a, b, c1, e2 in sparse[pg]:
                        ox[j] += c * a
                        ex[j] += c * b
                        om[j] += c * c1
                        em[j] += c * e2
                vals.append(rho_of((ox, ex, om, em)))
            vals.sort()
            return vals[round(0.025 * (B - 1))], vals[round(0.975 * (B - 1))]

        lo, hi = boot(1332)
        reps = [boot(13320 + i) for i in range(8)]
        sd = lambda xs: math.sqrt(sum((x - sum(xs) / len(xs)) ** 2 for x in xs) / (len(xs) - 1))
        res['boot'][name] = dict(lo=lo, hi=hi, se_lo=sd([r[0] for r in reps]),
                                 se_hi=sd([r[1] for r in reps]))
        # target-side noise on rho from noisy mid expectations is computed after the MC below

    # ---- Monte Carlo of the mid-line null
    keys = sorted(cells, key=lambda c: (sec_of[c[0]], c))
    ups = []
    lows = []
    nA = 0
    for c in keys:
        lst = cells[c]
        pgn = lst[0][0]
        ups.append([L.CIDX[u] * 12 for _, u, _ in lst])
        lows.append([L.CIDX[l] for _, _, l in lst])
    cut = sum(len(u) for c, u in zip(keys, ups) if sec_of[c[0]] == 'A')
    upflat = list(chain.from_iterable(ups))
    seven = set(L.CIDX[a] * 12 + L.CIDX[b] for a, b in L.SEVEN)
    ds = random.Random(1332)
    sums = Counter()
    sqs = Counter()
    tot_hits = {'AB': 0, 'A': 0, 'B': 0}
    obs7 = {s: sum(tabs[s]['mo'].get(p, 0) for p in L.SEVEN) for s in secs}
    t7 = {'AB': [], 'A': [], 'B': []}
    shuffle = ds.shuffle
    for _ in range(draws):
        for lw in lows:
            if len(lw) > 1:
                shuffle(lw)
        flat = list(chain.from_iterable(lows))
        cnt = Counter(map(add, upflat, flat))
        for k, v in cnt.items():
            sums[k] += v
            sqs[k] += v * v
        ca = Counter(map(add, upflat[:cut], flat[:cut]))
        cb = Counter(map(add, upflat[cut:], flat[cut:]))
        a7 = sum(ca[k] for k in seven)
        b7 = sum(cb[k] for k in seven)
        for s, v in (('A', a7), ('B', b7), ('AB', a7 + b7)):
            t7[s].append(v)
            if v >= obs7[s]:
                tot_hits[s] += 1
    sd_cell = {}
    mean_cell = {}
    for k in sums:
        m = sums[k] / draws
        mean_cell['%s>%s' % (L.CLASSES[k // 12], L.CLASSES[k % 12])] = m
        sd_cell['%s>%s' % (L.CLASSES[k // 12], L.CLASSES[k % 12])] = math.sqrt(max(sqs[k] / draws - m * m, 0.0))
    res['mc'] = dict(draws=draws, mean_cell=mean_cell, sd_cell=sd_cell)
    res['seven'] = {}
    exact7 = {s: sum(tabs[s]['me'].get(p, 0.0) for p in L.SEVEN) for s in secs}
    for s in secs:
        v = t7[s]
        m = sum(v) / draws
        res['seven'][s] = dict(obs=obs7[s], exact=exact7[s], mc_mean=m,
                               mc_sd=math.sqrt(sum((x - m) ** 2 for x in v) / (draws - 1)),
                               p=(1 + tot_hits[s]) / (1 + draws))

    # ---- target-side noise on rho from noisy expectations (N_t = 1908)
    NT = 1908
    nz = random.Random(13321)
    res['rho_noise'] = {}
    for name, (s, plist) in sets.items():
        d = tabs[s]
        base = ([d['oo'].get(p, 0) for p in plist], [d['oe'].get(p, 0.0) for p in plist],
                [d['mo'].get(p, 0) for p in plist], [d['me'].get(p, 0.0) for p in plist])
        r = []
        for _ in range(400):
            em = []
            for p, e0 in zip(plist, base[3]):
                sdc = res['mc']['sd_cell'].get('%s>%s' % p, 0.0)
                em.append(max(e0 + nz.gauss(0, sdc / math.sqrt(NT)), 1e-9))
            r.append(rho_of((base[0], base[1], base[2], em)))
        m = sum(r) / len(r)
        res['rho_noise'][name] = math.sqrt(sum((x - m) ** 2 for x in r) / (len(r) - 1))

    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, 'recount_%s_%s.json' % (reading, conv)), 'w') as f:
        json.dump(res, f, sort_keys=True, indent=1)


if __name__ == '__main__':
    main()
