"""T1683: independent recount of the recto/verso drift (GC2a). Standard library only.

python3 -I -B scripts/t1683.py real <dl> <outdir>
python3 -I -B scripts/t1683.py control <dl> <outdir> <arm> [copies]
"""
import json, math, os, random, re, sys
from collections import Counter
from operator import itemgetter

G3 = ('cth', 'ckh', 'cph', 'cfh')
G2 = ('ch', 'sh')
BOOT = 1000
SEED = 1634
MINTOK = 30
PAIRS = ('ch', 'o', 't')
PAIRNAME = {'ch': 'ch/sh', 'o': 'o/qo', 't': 't/k'}


def glyphs(w):
    out = []
    i = 0
    while i < len(w):
        if w[i:i + 3] in G3:
            out.append(w[i:i + 3]); i += 3
        elif w[i:i + 2] in G2:
            out.append(w[i:i + 2]); i += 2
        else:
            out.append(w[i]); i += 1
    return out


def load(dl):
    tab = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'results', 't442', 't442b_tables.json')))['GC']
    pages = []
    cur = None
    for raw in open(dl + '/ivtff/GC2a-n.txt', encoding='latin-1'):
        l = raw.rstrip('\n')
        if not l or l.startswith('#'):
            continue
        m = re.match(r'<(f[^>.,]*)>\s+<!(.*)>\s*$', l)
        if m:
            lm = re.search(r'\$L=(\w)', m.group(2))
            cur = {'name': m.group(1), 'lang': lm.group(1) if lm else None, 'lines': []}
            pages.append(cur)
            continue
        m = re.match(r'<([^>,]*),([@+])(P[^>]*)>\s*(.*)$', l)
        if not m:
            continue
        t = re.sub(r'<[^>]*>', '', m.group(4))
        words = []
        for piece in re.split(r'[.,]', t):
            if not piece:
                continue
            ok = True
            out = []
            for u in re.findall(r'@\d+;|.', piece):
                e = tab.get(u)
                if u in ('?', '!') or e is None or e == '?':
                    ok = False
                    break
                out.append(e)
            if ok:
                words.append(''.join(out))
        if len(words) >= 4:
            cur['lines'].append(words)
    return pages


def keep(pages):
    out = []
    for p in pages:
        n = p['name']
        if not re.fullmatch(r'f\d+[rv]', n) or n in ('f101r', 'f101v'):
            continue
        if not p['lines']:
            continue
        p = dict(p)
        p['side'] = n[-1]
        out.append(p)
    return out


def twin_lists(pages):
    cnt = Counter()
    for p in pages:
        for w in p['lines']:
            for x in w[1:-1]:
                cnt[x] += 1
    big = {t for t, c in cnt.items() if c >= MINTOK}
    pairs = {'ch': set(), 'o': set(), 't': set()}
    for a in sorted(big):
        g = glyphs(a)
        if g[0] == 'ch':
            b = 'sh' + ''.join(g[1:])
            if b in big:
                pairs['ch'].add((a, b))
        if g[0] == 'o':
            b = 'q' + a
            if b in big:
                pairs['o'].add((a, b))
        for i, x in enumerate(g):
            if x in ('t', 'cth'):
                h = g[:i] + ['k' if x == 't' else 'ckh'] + g[i + 1:]
                b = ''.join(h)
                if b in big:
                    pairs['t'].add((a, b))
    return {k: sorted(v) for k, v in pairs.items()}, cnt


def fam_of(pair, w):
    g = glyphs(w)
    if pair == 'ch':
        return g[0] == 'ch'
    if pair == 'o':
        return g[0] == 'o'
    return 't' in g or 'cth' in g


def page_sums(page, types):
    """per type: [n, s] of mid-line rightwardness on a page"""
    n = {t: 0 for t in types}
    s = {t: 0.0 for t in types}
    for w in page['lines']:
        L = len(w)
        for j in range(1, L - 1):
            x = w[j]
            if x in n:
                n[x] += 1
                s[x] += j / (L - 1)
    return n, s


def dstat(plist, n, s):
    num = den = 0.0
    for a, b in plist:
        if n[a] > 0 and n[b] > 0:
            w = n[a] + n[b]
            num += w * (s[a] / n[a] - s[b] / n[b])
            den += w
    return num / den if den else None


def boot_draws(nR, nV, nb=BOOT, seed=SEED):
    rng = random.Random(seed)
    out = []
    for _ in range(nb):
        r = [rng.randrange(nR) for _ in range(nR)]
        v = [rng.randrange(nV) for _ in range(nV)]
        out.append((r, v))
    return out


def pct(vals):
    v = sorted(vals)
    return v[24], v[974]


def side_cols(pg_list, types):
    """columns by type: lists over pages"""
    nn = {t: [] for t in types}
    ss = {t: [] for t in types}
    for p in pg_list:
        n, s = page_sums(p, types)
        for t in types:
            nn[t].append(n[t]); ss[t].append(s[t])
    return nn, ss


def boot_diffs(draws, plists, W, cn, cs):
    """cn[side][t], cs[g][side][t]: columns. returns per-pair diffs list and pooled list"""
    per = {g: [] for g in PAIRS}
    pooled = []
    for r, v in draws:
        samp = {}
        for side, idx in (('r', r), ('v', v)):
            ig = itemgetter(*idx) if len(idx) > 1 else (lambda c, i=idx[0]: (c[i],))
            nn = {t: sum(ig(c)) for t, c in cn[side].items()}
            samp[side] = (nn, {g: {t: sum(ig(c)) for t, c in cs[g][side].items()} for g in PAIRS})
        tot = wsum = 0.0
        for g in PAIRS:
            dr = dstat(plists[g], samp['r'][0], samp['r'][1][g])
            dv = dstat(plists[g], samp['v'][0], samp['v'][1][g])
            if dr is None or dv is None:
                per[g].append(None)
                continue
            per[g].append(dv - dr)
            tot += W[g] * (dv - dr); wsum += W[g]
        pooled.append(tot / wsum)
    return per, pooled


def frame(pages):
    pl, cnt = twin_lists(pages)
    types = {g: sorted({x for ab in pl[g] for x in ab}) for g in PAIRS}
    alltypes = sorted({x for g in PAIRS for x in types[g]})
    W = {g: sum(cnt[a] + cnt[b] for a, b in pl[g]) for g in PAIRS}
    return pl, types, alltypes, W


def real(dl, out):
    allp = load(dl)
    pages = keep(allp)
    R = [p for p in pages if p['side'] == 'r']
    V = [p for p in pages if p['side'] == 'v']
    pl, types, alltypes, W = frame(pages)
    res = {'pages': {'r': len(R), 'v': len(V)},
           'lines': {'r': sum(len(p['lines']) for p in R), 'v': sum(len(p['lines']) for p in V)},
           'twins': {g: len(pl[g]) for g in PAIRS}, 'W': W,
           'dropped_pages': sorted(p['name'] for p in allp if p['name'] not in {q['name'] for q in pages}),
           'twin_lists': pl}
    groups = [('all', None), ('A', 'A'), ('B', 'B')]
    res['rows'] = {}
    for gname, lang in groups:
        Rg = [p for p in R if lang is None or p['lang'] == lang]
        Vg = [p for p in V if lang is None or p['lang'] == lang]
        if not Rg or not Vg:
            continue
        cn = {}; cs = {g: {} for g in PAIRS}
        for side, pgs in (('r', Rg), ('v', Vg)):
            nn, ss = side_cols(pgs, alltypes)
            cn[side] = nn
            for g in PAIRS:
                cs[g][side] = {t: ss[t] for t in types[g]}
        cn_ = {s: {t: c for t, c in cn[s].items()} for s in cn}
        # point values
        pv = {}
        for g in PAIRS:
            D = {}
            for side in 'rv':
                n = {t: sum(cn[side][t]) for t in alltypes}
                s = {t: sum(cs[g][side][t]) for t in types[g]}
                D[side] = dstat(pl[g], n, s)
            pv[g] = D
        draws = boot_draws(len(Rg), len(Vg))
        # restrict n columns to types in any pair
        per, pooled = boot_diffs(draws, pl, W, cn, cs)
        rows = {}
        tot = wsum = 0.0
        for g in PAIRS:
            d = pv[g]['v'] - pv[g]['r']
            tot += W[g] * d; wsum += W[g]
            vals = [x for x in per[g] if x is not None]
            lo, hi = pct(vals) if len(vals) == BOOT else (None, None)
            rows[g] = {'Dr': pv[g]['r'], 'Dv': pv[g]['v'], 'diff': d, 'lo': lo, 'hi': hi, 'nboot': len(vals)}
        lo, hi = pct(pooled)
        mean = sum(pooled) / BOOT
        sd = math.sqrt(sum((x - mean) ** 2 for x in pooled) / (BOOT - 1))
        rows['all'] = {'diff': tot / wsum, 'lo': lo, 'hi': hi, 'sd': sd, 'pages_r': len(Rg), 'pages_v': len(Vg)}
        res['rows'][gname] = rows
    json.dump(res, open(out + '/real.json', 'w'), indent=1, sort_keys=True)
    print(json.dumps({k: res[k] for k in ('pages', 'lines', 'twins', 'W')}))
    for gname, rows in res['rows'].items():
        for g in PAIRS + ('all',):
            r = rows[g]
            print(gname, g, ' '.join('%s=%+.4f' % (k, v) for k, v in r.items() if isinstance(v, float)))


# ---------------------------------------------------------------- controls

def calib(lines, plist, fam, fp, target, tag, ncopy=200, steps=16):
    """bisection on p so that mean D over ncopy shuffled+planted copies of lines equals target"""
    tw = sorted({x for ab in plist for x in ab})
    ti = {t: i for i, t in enumerate(tw)}
    n = [0] * len(tw)
    for w in lines:
        for x in w[1:-1]:
            if x in ti:
                n[ti[x]] += 1
    copies = []
    for c in range(ncopy):
        rng = random.Random('%s:cal:%d' % (tag, c))
        items = []
        s0 = [0.0] * len(tw)
        for w in lines:
            L = len(w)
            m = w[1:-1]
            rng.shuffle(m)
            for j, x in enumerate(m):
                k = ti.get(x)
                if k is not None:
                    s0[k] += (j + 1) / (L - 1)
            if any(fam[x] for x in m):
                items.append((L, m, [rng.random() for _ in m], [rng.random() for _ in m]))
        copies.append((s0, items))
    pidx = [(ti[a], ti[b]) for a, b in plist]

    def meanD(p):
        tot = 0.0
        for s0, items in copies:
            s = s0[:]
            for L, m0, u1, u2 in items:
                m = m0[:]
                q = len(m)
                for j in range(q - 1, -1, -1):
                    x = m[j]
                    if fam[x] and u1[j] < p:
                        cand = [k for k in range(j + 1, q) if not fam[m[k]]]
                        if cand:
                            k = cand[int(u2[j] * len(cand))]
                            y = m[k]
                            d = (k - j) / (L - 1)
                            m[j], m[k] = y, x
                            a = ti.get(x)
                            if a is not None:
                                s[a] += d
                            b = ti.get(y)
                            if b is not None:
                                s[b] -= d
            num = den = 0.0
            for ia, ib in pidx:
                if n[ia] and n[ib]:
                    w = n[ia] + n[ib]
                    num += w * (s[ia] / n[ia] - s[ib] / n[ib])
                    den += w
            tot += num / den
        return tot / len(copies)

    d1 = meanD(1.0)
    if d1 < target:
        return 1.0, d1, False
    lo, hi = 0.0, 1.0
    for _ in range(steps):
        mid = (lo + hi) / 2
        if meanD(mid) < target:
            lo = mid
        else:
            hi = mid
    p = (lo + hi) / 2
    return p, meanD(p), True


def plant_copy(page_list, fam, p, rng):
    """returns shuffled+planted lines per page"""
    out = []
    for pg in page_list:
        lines = []
        for w in pg['lines']:
            L = len(w)
            m = w[1:-1]
            rng.shuffle(m)
            q = len(m)
            for j in range(q - 1, -1, -1):
                x = m[j]
                if fam[x] and rng.random() < p:
                    cand = [k for k in range(j + 1, q) if not fam[m[k]]]
                    u = rng.random()
                    if cand:
                        k = cand[int(u * len(cand))]
                        m[j], m[k] = m[k], x
            lines.append([w[0]] + m + [w[-1]])
        out.append({'lines': lines})
    return out


def control(dl, out, arm, ncopy=20):
    allp = load(dl)
    pages = keep(allp)
    R = [p for p in pages if p['side'] == 'r']
    V = [p for p in pages if p['side'] == 'v']
    pl, types, alltypes, W = frame(pages)
    targets = {'planted': {'r': .015, 'v': .055}, 'equal': {'r': .035, 'v': .035}}[arm]
    draws = boot_draws(len(R), len(V))
    cn = {}
    for side, pgs in (('r', R), ('v', V)):
        cn[side] = side_cols(pgs, alltypes)[0]
    famc = {g: {} for g in PAIRS}
    for g in PAIRS:
        for p in pages:
            for w in p['lines']:
                for x in w:
                    if x not in famc[g]:
                        famc[g][x] = fam_of(g, x)
    info = {}
    copycols = [{g: {s: None for s in 'rv'} for g in PAIRS} for _ in range(ncopy)]
    for g in PAIRS:
        for side, pgs in (('r', R), ('v', V)):
            lines = [w for p in pgs for w in p['lines']]
            tag = '1683:%s:%s:%s' % (arm, g, side)
            p, got, reached = calib(lines, pl[g], famc[g], g, targets[side], tag)
            info['%s:%s' % (g, side)] = {'p': p, 'meanD': got, 'target': targets[side], 'reached': reached}
            print(arm, g, side, 'p=%.6f meanD=%+.5f target=%+.3f reached=%s' % (p, got, targets[side], reached), flush=True)
            for k in range(ncopy):
                rng = random.Random('1634:%s:%s:%s:%d' % (arm, g, side, k))
                cp = plant_copy(pgs, famc[g], p, rng)
                nn, ss = side_cols(cp, types[g])
                copycols[k][g][side] = ss
    results = []
    for k in range(ncopy):
        cs = {g: {s: copycols[k][g][s] for s in 'rv'} for g in PAIRS}
        per, pooled = boot_diffs(draws, pl, W, cn, cs)
        lo, hi = pct(pooled)
        # point difference on the copy
        tot = wsum = 0.0
        for g in PAIRS:
            D = {}
            for side in 'rv':
                n = {t: sum(cn[side][t]) for t in alltypes}
                s = {t: sum(cs[g][side][t]) for t in types[g]}
                D[side] = dstat(pl[g], n, s)
            tot += W[g] * (D['v'] - D['r']); wsum += W[g]
        results.append({'k': k, 'diff': tot / wsum, 'lo': lo, 'hi': hi})
        print(arm, k, '%+.4f %+.4f %+.4f' % (tot / wsum, lo, hi), flush=True)
    excl = sum(1 for r in results if r['lo'] > 0 or r['hi'] < 0)
    incl = ncopy - excl
    json.dump({'arm': arm, 'calibration': info, 'copies': results, 'excl0': excl, 'incl0': incl}, open('%s/control_%s.json' % (out, arm), 'w'), indent=1, sort_keys=True)
    print(arm, 'exclude0', excl, 'include0', incl)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'real':
        real(sys.argv[2], sys.argv[3])
    elif cmd == 'control':
        control(sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]) if len(sys.argv) > 5 else 20)
