"""T1582 recount under the reviewed code's conventions. Usage: t1582_final.py OUT.json"""
import collections
import html
import json
import os
import random
import re
import statistics
import sys
import time
import unicodedata

from t1582_load import DL

GLYPH = re.compile(r'cth|ckh|cph|cfh|ch|sh|[a-z]')
GROUPS = ('all', '1', '2', '3', '5', 'A-1')
CELLS = (('1A', '1', 'A'), ('2B', '2', 'B'), ('3A', '3', 'A'), ('3B', '3', 'B'), ('5B', '5', 'B'), ('A-1A', 'A-1', 'A'))
TARGET_HALF, TARGET_FULL = .0529 / 2, .0529
# a line is (language, page, words, gap flags, paragraph start, paragraph end)


def log(t):
    print(f'{time.strftime("%H:%M:%S")} {t}', file=sys.stderr, flush=True)


def text_of(name):
    with open(os.path.join(DL, 'ivtff', name), encoding='utf-8') as fh:
        return fh.read().split('\n')


def lines(name):
    lang, out = {}, []
    for raw in text_of(name):
        h = re.match(r'<(f\d+[rv]\d?)>\s.*\$L=([AB])', raw)
        if h:
            lang[h[1]] = h[2]
            continue
        m = re.match(r'<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)', raw)
        if not m:
            continue
        t = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]', r'\1', m[4]).replace('<->', '.GAP.')
        start, end = '<%>' in t or m[3] == '@', '<$>' in t
        t = re.sub(r'\{([^}]*)\}', r'\1', re.sub(r'<[^>]*>', '', t)).replace(',', '.')
        ws, gaps, gap = [], [], False
        for x in t.split('.'):
            if x == 'GAP':
                gap = True
            elif re.fullmatch(r'[a-z]+', x):
                ws.append(tuple(GLYPH.findall(x)))
                gaps.append(gap and len(ws) > 1)
                gap = False
        if ws and m[1] in lang:
            out.append((lang[m[1]], m[1], ws, gaps, start, end))
    return out


def by_hand(reading):
    hand = {}
    for raw in text_of('ZL3b-n.txt'):
        m = re.match(r'<(f\w+)>\s+<!(.*)>', raw)
        if m:
            hand[m[1]] = dict(re.findall(r'\$(\w)=([^\s>]+)', m[2])).get('H')
    L = lines({'ZL3b': 'ZL3b-n.txt', 'IT2a': 'IT2a-n.txt'}[reading])
    out = collections.defaultdict(list)
    out['all'] = L
    for ln in L:
        h = hand.get(ln[1])
        if h in (None, '@'):
            continue
        out[h].append(ln)
        if ln[0] == 'A' and h != '1':
            out['A-1'].append(ln)
    return out


def cell_words(L, lay):
    return [w for ln in L if ln[0] == lay for w in ln[2] if len(w) >= 2]


def offsets(ws):
    o, x = [], 0
    for w in ws:
        o.append(x)
        x += len(w) + 1
    return o, x - 1


def cover(off, at):
    k = 0
    while k + 1 < len(off) and off[k + 1] <= at:
        k += 1
    return k


def same_para(L, i, j):
    return (all(L[k][1] == L[j][1] for k in range(i, j + 1)) and not any(L[k][4] for k in range(i + 1, j + 1))
            and not any(L[k][5] for k in range(i, j)))


def collect(L, rng):
    """Vertical pairs per offset d. The draw of an 'other' line only advances rng, as in the reviewed null."""
    out = {d: [] for d in (-2, -1, 0, 1, 2)}
    bypage = collections.defaultdict(list)
    for i, ln in enumerate(L):
        if not any(ln[3]):
            bypage[ln[1]].append(i)
    for i in range(1, len(L)):
        a, b = L[i - 1], L[i]
        if not same_para(L, i - 1, i) or any(a[3]) or any(b[3]):
            continue
        oa = offsets(a[2])[0]
        ob, nb = offsets(b[2])
        for d in out:
            for k in range(1, len(b[2])):
                c = cover(oa, ob[k]) + d
                if 0 <= c < len(a[2]):
                    out[d].append(((b[1], min(4, 5 * ob[k] // max(nb, 1)), i % 2), a[2][c][0], b[2][k][0]))
        far = [j for j in bypage[b[1]] if abs(j - i) > 2 and j % 2 != i % 2]
        if far:
            rng.choice(far)
    return out


def measure(L):
    rng = random.Random(358)
    P = collect(L, rng)
    res = {}
    for d, pr in P.items():
        A = [p[1] for p in pr]
        B = [p[2] for p in pr]
        st = collections.defaultdict(list)
        for i, p in enumerate(pr):
            st[p[0]].append(i)
        # pairs that share a stratum are kept side by side so that the count needs no rebuild of B
        groups = [([A[i] for i in idx], [B[i] for i in idx]) for idx in st.values()]
        obs = sum(x == y for x, y in zip(A, B))
        sims = []
        for _ in range(1000):
            total = 0
            for a, b in groups:
                v = b[:]
                rng.shuffle(v)
                for x, y in zip(a, v):
                    if x == y:
                        total += 1
            sims.append(total)
        m = statistics.mean(sims)
        s = statistics.pstdev(sims) or 1e-9
        res[d] = dict(n=len(pr), oe=obs / max(m, 1e-9), z=(obs - m) / s, se=obs / m * s / m / 1000 ** .5)
    peak = res[0]['oe'] - (res[-2]['oe'] + res[2]['oe']) / 2
    se = (res[0]['se'] ** 2 + (res[-2]['se'] ** 2 + res[2]['se'] ** 2) / 4) ** .5
    return dict(n=res[0]['n'], oe0=res[0]['oe'], oe_m2=res[-2]['oe'], oe_p2=res[2]['oe'], z0=res[0]['z'], peak=peak,
                se_peak=se, se_oe0=res[0]['se'], se_m2=res[-2]['se'], se_p2=res[2]['se'])


def fast_peak(L):
    P = collect(L, random.Random(0))
    oe = {}
    for d in (-2, 0, 2):
        st = collections.defaultdict(lambda: [collections.Counter(), collections.Counter(), 0])
        o = 0
        for s, u, w in P[d]:
            x = st[s]
            x[0][u] += 1
            x[1][w] += 1
            x[2] += 1
            o += u == w
        e = sum(sum(c * x[1][g] for g, c in x[0].items()) / x[2] for x in st.values())
        oe[d] = o / e
    return oe[0] - (oe[-2] + oe[2]) / 2


def copy_lines(L):
    return [(a, b, list(ws), g, s, e) for a, b, ws, g, s, e in L]


def shuffled_base(L, seed):
    rng = random.Random(seed)
    slots = collections.defaultdict(list)
    for i, ln in enumerate(L):
        for k in range(1, len(ln[2])):
            slots[ln[1], min(4, 5 * k // len(ln[2]))].append((i, k))
    out = copy_lines(L)
    for pos in slots.values():
        v = [L[i][2][k] for i, k in pos]
        rng.shuffle(v)
        for (i, k), w in zip(pos, v):
            out[i][2][k] = w
    return out


def plant(L, frac, seed):
    if frac <= 0:
        return [tuple(ln) for ln in L]
    rng = random.Random(seed)
    out = copy_lines(L)
    bypage = collections.defaultdict(list)
    for i, ln in enumerate(out):
        for k in range(1, len(ln[2])):
            bypage[ln[1]].append((i, k))
    for i in range(1, len(out)):
        up, lo = out[i - 1][2], out[i][2]
        if out[i][4] or out[i][1] != out[i - 1][1]:
            continue
        for k in range(1, len(lo)):
            g = up[cover(offsets(up)[0], offsets(lo)[0][k])][0]
            if lo[k][0] != g and rng.random() < frac:
                c = [(j, m) for j, m in bypage[out[i][1]] if j > i and out[j][2][m][0] == g]
                if c:
                    j, m = rng.choice(c)
                    lo[k], out[j][2][m] = out[j][2][m], lo[k]
    return out


def calibrate(L, target):
    bases = [shuffled_base(L, s) for s in (691000, 691001, 691002)]
    b0 = statistics.mean(fast_peak(b) for b in bases)

    def added(f):
        return statistics.mean(fast_peak(plant(b, f, 691500 + i)) for i, b in enumerate(bases)) - b0

    top = added(1.0)
    if top < target:
        return 1.0, top
    lo, hi, best = 0., 1., (9., 0., 0.)
    for _ in range(14):
        mid = (lo + hi) / 2
        a = added(mid)
        if abs(a - target) < best[0]:
            best = (abs(a - target), mid, a)
        if a < target:
            lo = mid
        else:
            hi = mid
    return best[1], best[2]


def mf(ws):
    tot = collections.Counter(s for w in ws for s in w)
    fin = collections.Counter(w[-1] for w in ws)
    return sum(fin[w[-1]] / tot[w[-1]] for w in ws) / len(ws)


def window_values(ws):
    rng = random.Random(402)
    return [mf(ws[i:i + 150]) for i in (rng.randrange(len(ws) - 150) for _ in range(200))]


def lock(ws):
    return statistics.mean(window_values(ws))


def shuffle_words(ws, seed):
    rng = random.Random(seed)
    out = []
    for w in ws:
        v = list(w)
        rng.shuffle(v)
        out.append(tuple(v))
    return out


def restore(orig, shuf, q, seed):
    rng = random.Random(seed)
    return [o if rng.random() < q else s for o, s in zip(orig, shuf)]


def pct95(xs):
    s = sorted(xs)
    pos = .95 * (len(s) - 1)
    lo = int(pos)
    return s[lo] if lo + 1 >= len(s) else s[lo] + (pos - lo) * (s[lo + 1] - s[lo])


def calibrate10(ws):
    real = lock(ws)
    bases = [shuffle_words(ws, 720900 + i) for i in range(5)]
    bv = [lock(b) for b in bases]
    b = statistics.mean(bv)
    target = (b + real) / 2

    def planted(q):
        return [lock(restore(ws, x, q, 721900 + i)) for i, x in enumerate(bases)]

    lo, hi, best = 0., 1., None
    for _ in range(14):
        mid = (lo + hi) / 2
        v = statistics.mean(planted(mid))
        if best is None or abs(v - target) < best[0]:
            best = (abs(v - target), mid, v)
        if v < target:
            lo = mid
        else:
            hi = mid
    q = best[1]
    p = planted(q)
    slope = (statistics.mean(planted(q + .05)) - statistics.mean(planted(q - .05))) / .1
    return dict(q=q, planted=best[2], base=b, real=real, target=target, base_sd=statistics.pstdev(bv),
                se_q=((statistics.stdev(p) ** 2 + statistics.stdev(bv) ** 2 / 4) / 5) ** .5 / slope,
                planted_sd=statistics.stdev(p))


def boot_pages(L, rng):
    pg = sorted({ln[1] for ln in L})
    by = collections.defaultdict(list)
    for ln in L:
        by[ln[1]].append(ln)
    out = []
    for k, p in enumerate(rng.choice(pg) for _ in pg):
        out += [(a, f'{b}#{k}', *rest) for a, b, *rest in by[p]]
    return out


def interval(draws):
    s = sorted(draws)
    lo = lambda v: sorted(v)[int(.025 * len(v))]
    hi = lambda v: sorted(v)[int(.975 * len(v)) - 1]
    rng = random.Random(1582)
    res = [[], []]
    for _ in range(2000):
        v = sorted(rng.choice(draws) for _ in draws)
        res[0].append(v[int(.025 * len(v))])
        res[1].append(v[int(.975 * len(v)) - 1])
    return dict(boot_lo=lo(s), boot_hi=hi(s), boot_se_lo=statistics.stdev(res[0]), boot_se_hi=statistics.stdev(res[1]))


def bible(name):
    with open(os.path.join(DL, 'bible', name + '.xml'), encoding='utf-8') as fh:
        raw = fh.read()
    out = []
    for seg in re.findall(r"""<seg id=['"]b\.\w+\.\d+\.\d+['"][^>]*>(.*?)</seg>""", raw, flags=re.S):
        out += re.findall(r'[^\W\d_]+', html.unescape(seg).lower())
    ws = [tuple(c for c in unicodedata.normalize('NFD', w) if unicodedata.category(c).startswith('L')) for w in out]
    return [w for w in ws if len(w) >= 2][:40000]


def main(out):
    res = {}
    H = {r: by_hand(r) for r in ('ZL3b', 'IT2a')}
    for r, hh in H.items():
        res[f'counts_{r}'] = {g: dict(lines=len(hh[g]), words=sum(len(ln[2]) for ln in hh[g]),
                                      words2=sum(len(w) >= 2 for ln in hh[g] for w in ln[2]),
                                      A=len(cell_words(hh[g], 'A')), B=len(cell_words(hh[g], 'B'))) for g in GROUPS}
    for r, hh in H.items():
        log(f'item6 real {r}')
        rng = random.Random(692)
        real = {}
        for g in GROUPS:
            m = measure(hh[g])
            draws = [fast_peak(boot_pages(hh[g], rng)) for _ in range(500)]
            real[g] = dict(m, lines=len(hh[g]), fast_peak=fast_peak(hh[g]), **interval(draws))
        res[f'real6_{r}'] = real
        log(f'item10 real {r}')
        rng = random.Random(692)
        real = {}
        for g in GROUPS:
            for k in 'AB':
                ws = cell_words(hh[g], k)
                if len(ws) <= 150:
                    continue
                v = window_values(ws)
                sub = [ln for ln in hh[g] if ln[0] == k]
                draws = []
                for _ in range(200):
                    w = [x for ln in boot_pages(sub, rng) for x in ln[2] if len(x) >= 2]
                    if len(w) > 150:
                        draws.append(lock(w))
                real[g + k] = dict(value=statistics.mean(v), words=len(ws), **interval(draws),
                                   window_sd=statistics.pstdev(mf(ws[i:i + 150]) for i in range(0, len(ws) - 150, 25)))
        res[f'real10_{r}'] = real
    log('item10 gate')
    cal = {k: calibrate10(cell_words(H['ZL3b']['all'], k)) for k in 'AB'}
    res['calib10'] = cal
    for r, hh in H.items():
        for cell, g, k in CELLS:
            ws = cell_words(hh[g], k)
            bases = [shuffle_words(ws, 720100 + i) for i in range(20)]
            bv = [lock(b) for b in bases]
            pv = [lock(restore(ws, b, cal[k]['q'], 721100 + i)) for i, b in enumerate(bases)]
            bar = pct95(bv)
            res[f'gate10_{r}_{cell}'] = dict(words=len(ws), base=bv, half=pv, bar=bar, detected=sum(p > bar for p in pv))
    log('bibles')
    for name in ('Latin', 'Italian', 'German', 'English', 'French', 'Spanish'):
        ws = bible(name)
        bv = [lock(shuffle_words(ws, 720100 + i)) for i in range(20)]
        v = window_values(ws)
        res[f'ctrl10_{name}'] = dict(words=len(ws), real=statistics.mean(v), window_sd=statistics.stdev(v), base=bv,
                                     bar=pct95(bv), base_mean=sum(bv) / len(bv))
    log('calibration 6')
    L = H['ZL3b']['all']
    bases = [shuffled_base(L, 720500 + i) for i in range(6)]
    real = res['real6_ZL3b']['all']
    base_peaks = [measure(x)['peak'] for x in bases]
    b = statistics.mean(base_peaks)
    frac, added = calibrate(L, TARGET_HALF)
    pl = [measure(plant(x, frac, 721500 + i))['peak'] for i, x in enumerate(bases)]
    half = (b + real['peak']) / 2
    v = statistics.mean(pl)
    res['calib6'] = dict(frac=frac, cal_added=added, rows=[dict(base=x, planted=y) for x, y in zip(base_peaks, pl)],
                         base=b, planted=v, halfway=half, rel_err=abs(v - half) / half)
    log('diagnostic 6')
    rows = []
    for i in range(15):
        x = shuffled_base(L, 723000 + i)
        rows.append(dict(base=measure(x)['peak'], planted=measure(plant(x, frac, 724000 + i))['peak'], base_fast=fast_peak(x)))
    res['diag6'] = rows
    for r, hh in H.items():
        for g in GROUPS[1:]:
            log(f'design {r} {g}')
            ls = hh[g]
            kinds = [('neg', 0, 692000), ('half', TARGET_HALF, 693000)]
            if g in ('1', '2', '3'):
                kinds.append(('full', TARGET_FULL, 694000))
            got = {}
            for kind, target, seed in kinds:
                f = calibrate(ls, target)[0] if target else 0
                ms = []
                for i in range(20):
                    x = shuffled_base(ls, 692000 + i)
                    ms.append(measure(plant(x, f, seed + i) if target else x))
                got[kind] = ([m['peak'] for m in ms], [m['z0'] for m in ms], f)
            bar, zbar = pct95(got['neg'][0]), pct95(got['neg'][1])
            d = dict(neg=got['neg'][0], neg_z=got['neg'][1], half=got['half'][0], frac=got['half'][2], bar=bar, z_bar=zbar,
                     detected=sum(p > bar for p in got['half'][0]), z_detected=sum(p > zbar for p in got['half'][1]))
            if 'full' in got:
                d.update(full_detected=sum(p > bar for p in got['full'][0]),
                         full_z_detected=sum(p > zbar for p in got['full'][1]))
            res[f'design_{r}_{g}'] = d
    with open(out, 'w') as fh:
        json.dump(res, fh, indent=1, sort_keys=True)
    log('done')


if __name__ == '__main__':
    main(sys.argv[1])
