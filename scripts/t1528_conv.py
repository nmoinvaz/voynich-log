"""T1528: items 6 and 10 by hand under T692's code conventions. Plan: results/t1528/plan.md.
Usage: python3 -B t1528_conv.py DL OUT.json
Item 6 on the real hands runs the 1,000 permutations; the 600 gate texts use exact permutation moments."""
import json, math, random, re, statistics, sys
from collections import Counter, defaultdict
from t1528_recount import GLYPH, GROUPS, moments

DS = (-2, -1, 0, 1, 2)


def load(dl, name):
    """Lines as (lang, page, words, gap flags, paragraph start, paragraph end)."""
    lang, out = {}, []
    for raw in open(f'{dl}/ivtff/{name}', encoding='utf-8'):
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
        words, gaps, gap = [], [], False
        for x in t.split('.'):
            if x == 'GAP':
                gap = True
            elif re.fullmatch('[a-z]+', x):
                words.append(GLYPH.findall(x))
                gaps.append(gap and len(words) > 1)
                gap = False
        if words and lang.get(m[1]):
            out.append((lang[m[1]], m[1], words, gaps, start, end))
    return out


def hands(dl):
    out = {}
    for raw in open(f'{dl}/ivtff/ZL3b-n.txt', encoding='utf-8'):
        m = re.match(r'<(f\w+)>\s+<!(.*)>', raw)
        if m:
            out[m[1]] = dict(re.findall(r'\$(\w)=([^\s>]+)', m[2])).get('H')
    return out


def by_hand(lines, hand_of):
    out = {g: [] for g in GROUPS}
    out['all'] = lines
    for l in lines:
        h = hand_of.get(l[1])
        if h in (None, '@'):
            continue
        out.setdefault(h, []).append(l)
        if l[0] == 'A' and h != '1':
            out['A-1'].append(l)
    return out


def offsets(ws):
    out, x = [], 0
    for w in ws:
        out.append(x)
        x += len(w) + 1
    return out, x - 1


def cover(ws, off, at):
    k = 0
    while k + 1 < len(ws) and off[k + 1] <= at:
        k += 1
    return k


def collect(L, r=None):
    out = {d: [] for d in DS}
    pages = defaultdict(list)
    for i, l in enumerate(L):
        if not any(l[3]):
            pages[l[1]].append(i)
    for i in range(1, len(L)):
        a, b = L[i - 1], L[i]
        if a[1] != b[1] or b[4] or a[5] or any(a[3]) or any(b[3]):
            continue
        oa, _ = offsets(a[2])
        ob, nb = offsets(b[2])
        for d in DS:
            for k in range(1, len(b[2])):
                c = cover(a[2], oa, ob[k]) + d
                if 0 <= c < len(a[2]):
                    out[d].append(((b[1], min(4, 5 * ob[k] // max(nb, 1)), i % 2), a[2][c][0], b[2][k][0]))
        if r:  # the run draws an unrelated far line here, from the same generator
            far = [j for j in pages[b[1]] if abs(j - i) > 2 and j % 2 != i % 2]
            if far:
                r.choice(far)
    return out


def strata(pairs):
    out = {}
    for key, up, low in pairs:
        a, b = out.setdefault(key, ([], []))
        a.append(low)
        b.append(up)
    return out


def exact(L):
    """Peak and z0 from the permutation's exact mean and variance."""
    pairs = collect(L)
    m = {d: moments(strata(pairs[d])) for d in (-2, 0, 2)}
    oe = {d: v[0] / v[1] for d, v in m.items()}
    obs, mean, var, n = m[0]
    peak = oe[0] - (oe[-2] + oe[2]) / 2
    z0 = (obs - mean) / math.sqrt(var)
    return {'n': n, 'oe0': oe[0], 'peak': peak, 'z0': z0, 'positive': peak >= .05 and z0 >= 4,
            'rel': {str(d): math.sqrt(v[2]) / v[1] for d, v in m.items()}}


def permuted(L):
    """The item as run: one Random(358), 1,000 permutations for each of the five offsets in turn."""
    r, oe, z, sd = random.Random(358), {}, {}, {}
    pairs = collect(L, r)
    for d in DS:
        P = pairs[d]
        A, B = [p[1] for p in P], [p[2] for p in P]
        st = defaultdict(list)
        for i, p in enumerate(P):
            st[p[0]].append(i)
        groups = [([A[i] for i in idx], [B[i] for i in idx]) for idx in st.values()]
        null = []
        for _ in range(1000):
            s = 0
            for up, low in groups:
                v = low[:]
                r.shuffle(v)
                s += sum(map(str.__eq__, up, v))
            null.append(s)
        obs, mean = sum(map(str.__eq__, A, B)), statistics.mean(null)
        oe[d], sd[d] = obs / mean, statistics.pstdev(null)
        z[d] = (obs - mean) / sd[d]
    peak = oe[0] - (oe[-2] + oe[2]) / 2
    return {'n': len(pairs[0]), 'oe0': oe[0], 'peak': peak, 'z0': z[0], 'positive': peak >= .05 and z[0] >= 4}


def boot_pages(L, r):
    by = defaultdict(list)
    for l in L:
        by[l[1]].append(l)
    pages = sorted(by)
    out = []
    for k, p in enumerate(r.choice(pages) for _ in pages):
        out += [(a, f'{b}#{k}', *rest) for a, b, *rest in by[p]]
    return out


def mf(ws):
    every = Counter(s for w in ws for s in w)
    final = Counter(w[-1] for w in ws)
    return sum(final[w[-1]] / every[w[-1]] for w in ws) / len(ws)


def windows(ws, r):
    return statistics.mean(mf(ws[i:i + 150]) for i in (r.randrange(len(ws) - 150) for _ in range(200)))


def long_words(L):
    return [tuple(w) for l in L for w in l[2] if len(w) >= 2]


def item10(L, r):
    out = {}
    for lang in 'AB':
        sub = [l for l in L if l[0] == lang]
        ws = long_words(sub)
        if len(ws) <= 150:
            continue
        rng = random.Random(402)
        each = [mf(ws[i:i + 150]) for i in (rng.randrange(len(ws) - 150) for _ in range(200))]
        boot = sorted(windows(w, random.Random(402)) for w in (long_words(boot_pages(sub, r)) for _ in range(200))
                      if len(w) > 150)
        out[lang] = {'words': len(ws), 'value': statistics.mean(each), 'draw_sd': statistics.pstdev(each),
                     'window_sd': statistics.pstdev(mf(ws[i:i + 150]) for i in range(0, len(ws) - 150, 25)),
                     'boot_lo': boot[int(.025 * len(boot))], 'boot_hi': boot[int(.975 * len(boot)) - 1],
                     'boot_all': boot}
    low = min(out, key=lambda k: out[k]['value'])
    return {'layouts': out, 'low': low, 'value': out[low]['value'], 'positive': out[low]['value'] >= 0.7767881393774853}


def shuffled_base(L, seed):
    r = random.Random(seed)
    slots = defaultdict(list)
    for i, l in enumerate(L):
        for k in range(1, len(l[2])):
            slots[(l[1], min(4, 5 * k // len(l[2])))].append((i, k))
    out = [(a, b, list(ws), g, s, e) for a, b, ws, g, s, e in L]
    for pos in slots.values():
        v = [L[i][2][k] for i, k in pos]
        r.shuffle(v)
        for (i, k), w in zip(pos, v):
            out[i][2][k] = w
    return out


def plant(L, frac, seed):
    r = random.Random(seed)
    out = [(a, b, list(ws), g, s, e) for a, b, ws, g, s, e in L]
    by = defaultdict(list)
    for i, l in enumerate(out):
        for k in range(1, len(l[2])):
            by[l[1]].append((i, k))
    for i in range(1, len(out)):
        up, low = out[i - 1][2], out[i][2]
        if out[i][4] or out[i][1] != out[i - 1][1]:
            continue
        for k in range(1, len(low)):
            g = up[cover(up, offsets(up)[0], offsets(low)[0][k])][0]
            if low[k][0] != g and r.random() < frac:
                c = [(j, m) for j, m in by[out[i][1]] if j > i and out[j][2][m][0] == g]
                if c:
                    j, m = r.choice(c)
                    low[k], out[j][2][m] = out[j][2][m], low[k]
    return out


def calibrate(L, target):
    bases = [shuffled_base(L, s) for s in (691000, 691001, 691002)]
    start = [exact(b)['peak'] for b in bases]

    def added(f, i):
        return exact(plant(bases[i], f, 691500 + i))['peak'] - start[i]

    def search(one):
        lo, hi, best = 0.0, 1.0, (9.0, 0.0, 0.0)
        for _ in range(14):
            mid = (lo + hi) / 2
            a = one(mid)
            if abs(a - target) < best[0]:
                best = (abs(a - target), mid, a)
            if a < target:
                lo = mid
            else:
                hi = mid
        return best[1], best[2]

    frac, got = search(lambda f: sum(added(f, i) for i in range(3)) / 3)
    fracs = [search(lambda f: added(f, i))[0] for i in range(3)]
    each = [added(frac, i) for i in range(3)]
    return {'frac': frac, 'added': got, 'frac_se': statistics.stdev(fracs) / math.sqrt(3),
            'added_se': statistics.stdev(each) / math.sqrt(3)}


def gate(L):
    cal = {k: calibrate(L, t) for k, t in (('half', .0529 / 2), ('full', .0529))}
    runs = {'neg': [], 'half': [], 'full': []}
    for i in range(20):
        base = shuffled_base(L, 692000 + i)
        for kind, rows in runs.items():
            text = base
            if kind != 'neg':
                text = plant(base, cal[kind]['frac'], (693000 if kind == 'half' else 694000) + i)
            r = exact(text)
            rows.append({'peak': r['peak'], 'z0': r['z0'], 'positive': r['positive']})
    return {'cal': cal, 'runs': runs}


def checks_on_pooled(L):
    frac, got = calibrate_value(L['all'])
    base = permuted(shuffled_base(L['all'], 7))
    return {'cal_frac': frac, 'cal_added': got, 'base_peak': base['peak'], 'base_z0': base['z0']}


def calibrate_value(L):
    c = calibrate(L, .0529 / 2)
    return c['frac'], c['added']


def main(dl, out):
    hand_of = hands(dl)
    res = {}
    for reading, name in (('ZL3b', 'ZL3b-n.txt'), ('IT2a', 'IT2a-n.txt')):
        G = by_hand(load(dl, name), hand_of)
        res[reading] = {g: {} for g in GROUPS}
        r6, r10 = random.Random(692), random.Random(692)
        for g in GROUPS:
            L, x = G[g], res[reading][g]
            x['lines'] = len(L)
            x['words'] = sum(len(l[2]) for l in L)
            x['words2'] = len(long_words(L))
            x['pages'] = len({l[1] for l in L})
            x['item6'] = permuted(L)
            x['item6']['exact'] = exact(L)
            pks = sorted(exact(boot_pages(L, r6))['peak'] for _ in range(500))
            x['item6'].update(boot_lo=pks[12], boot_hi=pks[486], boot_all=pks)
            x['item10'] = item10(L, r10)
            if g != 'all':
                x['gate'] = gate(L)
            print(reading, g, x['lines'], x['item6']['n'], round(x['item6']['peak'], 4), round(x['item6']['z0'], 2),
                  round(x['item10']['value'], 4), flush=True)
        if reading == 'ZL3b':
            res['pooled_checks'] = checks_on_pooled(G)
        res[reading + '_hand4_lines'] = len(G.get('4', []))
    json.dump(res, open(out, 'w'), sort_keys=True)


if __name__ == '__main__':
    main(*sys.argv[1:])
