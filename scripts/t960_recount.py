"""T960: independent recount of T941 (bench gallows readings, ZL3b vs IT2a).

usage: t960_recount.py DL OUT [--conv blind|reviewed]
Stdlib only. Does not import any repository script.
"""
import sys, re, os, csv, hashlib, bisect, random, itertools
from fractions import Fraction
from math import comb

CONV = {
    'blind': dict(locus_any_p=True, tok_split='.,', page_re=r'[^.>,]+', loc_chars='@+*=', loc_opt=False),
    'reviewed': dict(locus_any_p=True, tok_split='.,', page_re=r'f\d+[rv]\d?', loc_chars='@+*=~&/!', loc_opt=True),
}


def read_file(path, conv):
    """-> (lang by page, {key: [(lineno, tokens)]})"""
    lang, lines = {}, {}
    page = None
    cc = '[' + re.escape(conv['loc_chars']) + ']' + ('?' if conv['loc_opt'] else '')
    loc = re.compile(r'^<(' + conv['page_re'] + r')\.(\d+),(' + cc + r')(P\w*)>\s*(.*)$')
    hdr = re.compile(r'^<(' + conv['page_re'] + r')>\s+<!(.*)>')
    with open(path, encoding='latin-1') as f:
        for n, raw in enumerate(f, 1):
            raw = raw.rstrip('\n')
            m = hdr.match(raw)
            if m:
                lm = re.search(r'\$L=(\S)', m.group(2))
                lang[m.group(1)] = lm.group(1) if lm else None
                continue
            m = loc.match(raw)
            if not m:
                continue
            pg, num, _, pc, text = m.groups()
            if not conv['locus_any_p'] and pc != 'P0':
                continue
            lines.setdefault((pg, int(num)), []).append((n, tokens(text, conv)))
    return lang, lines


def tokens(text, conv):
    t = text
    if conv.get('gap', 'split') == 'split':
        t = t.replace('<->', '.').replace('<~>', '.')
    if conv.get('alt', 'first') == 'second':
        t = re.sub(r'\[([^\[\]:]*):([^\[\]]*)\]', r'\2', t)
    t = re.sub(r'<[^>]*>', '', t)
    # nested: [a:b] -> a, {x} -> x
    for _ in range(3):
        t = re.sub(r'\[([^\[\]:]*):[^\[\]]*\]', r'\1', t)
        t = re.sub(r'\{([^{}]*)\}', r'\1', t)
    t = re.sub(r'\[([^\[\]:]*):[^\[\]]*\]', r'\1', t)
    parts = re.split('[' + re.escape(conv['tok_split']) + ']', t)
    return [p for p in parts if p != '']


CHSH = True


def glyphs(w):
    out, i = [], 0
    while i < len(w):
        if w[i:i + 3] in ('cth', 'ckh', 'cph', 'cfh'):
            out.append(w[i:i + 3]); i += 3
        elif CHSH and w[i:i + 2] in ('ch', 'sh'):
            out.append(w[i:i + 2]); i += 2
        else:
            out.append(w[i]); i += 1
    return out


GAL = ('t', 'k', 'p', 'f', 'cth', 'ckh', 'cph', 'cfh')
PLAIN = ('t', 'k')
BENCH = ('cth', 'ckh')


def site(wa, wb):
    """-> None or (bench, initial, mismatch)"""
    if not (re.fullmatch('[a-z]+', wa) and re.fullmatch('[a-z]+', wb)):
        return None
    ga, gb = glyphs(wa), glyphs(wb)
    ia = [i for i, g in enumerate(ga) if g in GAL]
    ib = [i for i, g in enumerate(gb) if g in GAL]
    if len(ia) != 1 or len(ib) != 1:
        return None
    ia, ib = ia[0], ib[0]
    a, b = ga[ia], gb[ib]
    if (a in PLAIN and b in PLAIN):
        bench = False
    elif (a in BENCH and b in BENCH):
        bench = True
    else:
        return None
    if ga[:ia] != gb[:ib] or ga[ia + 1:] != gb[ib + 1:]:
        return None
    return bench, ia == 0, a != b


def compare(A, B, lang, conv):
    """A, B: line dicts. Yields coverage and site list."""
    keys = set(A) | set(B)
    cov = dict(keys_all=len(keys), keys_ab=0, nounique=0, unequal=0, equal=0, positions=0, eligible=0)
    sites = []  # (page, bench, initial, mism, lang, key, (lnA, lnB))
    for k in sorted(keys):
        if lang.get(k[0]) not in ('A', 'B'):
            continue
        cov['keys_ab'] += 1
        if len(A.get(k, ())) != 1 or len(B.get(k, ())) != 1:
            cov['nounique'] += 1
            cov.setdefault('nounique_list', []).append((k, len(A.get(k, ())), len(B.get(k, ())), (A.get(k) or [(0,)])[0][0], (B.get(k) or [(0,)])[0][0]))
            continue
        (la, ta), (lb, tb) = A[k][0], B[k][0]
        if len(ta) != len(tb):
            cov['unequal'] += 1
            continue
        cov['equal'] += 1
        cov['positions'] += len(ta)
        for wa, wb in zip(ta, tb):
            s = site(wa, wb)
            if s:
                cov['eligible'] += 1
                sites.append((k[0], s[0], s[1], s[2], lang[k[0]], k, (la, lb)))
    return cov, sites


def strata_of(sites):
    """stratum -> [bench sites, plain sites, total mismatches, bench mismatches, lang]"""
    d = {}
    for pg, bench, ini, mm, lg, k, ln in sites:
        e = d.setdefault((pg, int(ini)), [0, 0, 0, 0, lg])
        e[0 if bench else 1] += 1
        e[2] += mm
        if bench:
            e[3] += mm
    return d


def margins_tuples(d):
    return sorted((k, v[0], v[1], v[2]) for k, v in d.items())


def margin_hash(d):
    return hashlib.sha256(repr(margins_tuples(d)).encode('utf-8')).hexdigest()


def hyp_pmf(N, K, m):
    """integer weights over x for hypergeometric(N sites, K bench, m draws); denominator comb(N,m)"""
    lo, hi = max(0, m - (N - K)), min(K, m)
    return {x: comb(K, x) * comb(N - K, m - x) for x in range(lo, hi + 1)}, comb(N, m)


def convolve(strata, odds=1):
    """exact: returns (dict x -> integer weight, denominator). Weights 'odds**x' multiplied in."""
    dist, den = {0: 1}, 1
    for (pg, ini), v in sorted(strata.items()):
        nb, npl, mm = v[0], v[1], v[2]
        pm, d = hyp_pmf(nb + npl, nb, mm)
        new = {}
        for x, w in dist.items():
            for y, u in pm.items():
                new[x + y] = new.get(x + y, 0) + w * u * (odds ** y)
        dist, den = new, den * d
    return dist, den


def upper(dist, den, c):
    return Fraction(sum(w for x, w in dist.items() if x >= c), den)


def fmt(fr, nd=4):
    return f'{float(fr):.{nd}f}'


CLAIM = {
    'keys': 4024, 'nounique': 1, 'unequal': 1145, 'equal': 2878, 'positions': 23499, 'eligible': 10042,
    'pool': (8, 1125, 56, 8917, 8.08, .5804),
    'A': (3, 584, 14, 2373, 4.03, .8402),
    'B': (5, 541, 42, 6544, 4.06, .3821),
    'strata': 390, 'hash': 'a7ee41345b376b8441c58609b479a17b5e3302383c22573ba1d20b1538ad6672',
    'crit': 13, 'size': .03981, 'power': .91354, 'mc_null': 12, 'mc_plant': 187,
}


def tally(sites, lang=None):
    s = [x for x in sites if lang is None or x[4] == lang]
    st = strata_of(s)
    xb = sum(v[3] for v in st.values())
    nb = sum(v[0] for v in st.values())
    npl = sum(v[1] for v in st.values())
    xp = sum(v[2] - v[3] for v in st.values())
    E = sum(Fraction(v[2] * v[0], v[0] + v[1]) for v in st.values())
    dist, den = convolve(st)
    p = upper(dist, den, xb)
    return dict(xb=xb, nb=nb, xp=xp, np=npl, E=E, p=p, strata=st, dist=dist, den=den)


def critical(dist, den, alpha=Fraction(5, 100)):
    xs = sorted(dist)
    for c in xs:
        if upper(dist, den, c) <= alpha:
            return c
    return None


def mc_calls(dist, den, crit, conv_mc, seed_state, n=200):
    """integer cumulative weights in ascending x; returns calls, rng"""
    xs = sorted(dist)
    cum, t = [], 0
    for x in xs:
        t += dist[x]
        cum.append(t)
    calls = 0
    for _ in range(n):
        if conv_mc == 'randrange':
            r = seed_state.randrange(t)
        else:
            r = int(seed_state.random() * t)
        x = xs[bisect.bisect_right(cum, r)]
        calls += x >= crit
    return calls


def mc_trials(null_dist, null_den, plant_dist, plant_den, crit, conv_mc):
    rng = random.Random(941)
    a = mc_calls(null_dist, null_den, crit, conv_mc, rng)
    b = mc_calls(plant_dist, plant_den, crit, conv_mc, rng)
    return a, b


def brute_check():
    """control: enumerate every flag assignment for a few tiny strata"""
    toy = {('a', 0): [2, 1, 1, 0, 'A'], ('a', 1): [1, 2, 2, 0, 'A'], ('b', 0): [2, 2, 1, 0, 'B'], ('b', 1): [1, 1, 1, 0, 'B']}
    dist, den = convolve(toy)
    cnt, tot = {}, 0
    per = []
    for (k, (nb, npl, m, _, _)) in sorted(toy.items()):
        n = nb + npl
        opts = []
        for sel in itertools.combinations(range(n), m):
            opts.append(sum(1 for i in sel if i < nb))
        per.append(opts)
    for combo in itertools.product(*per):
        x = sum(combo)
        cnt[x] = cnt.get(x, 0) + 1
        tot += 1
    return all(Fraction(dist.get(x, 0), den) == Fraction(cnt.get(x, 0), tot) for x in set(dist) | set(cnt))


def main():
    dl, out = sys.argv[1], sys.argv[2]
    cname = 'blind'
    if '--conv' in sys.argv:
        cname = sys.argv[sys.argv.index('--conv') + 1]
    conv = CONV[cname]
    os.makedirs(out, exist_ok=True)
    zp, ip = os.path.join(dl, 'ivtff', 'ZL3b-n.txt'), os.path.join(dl, 'ivtff', 'IT2a-n.txt')
    lang, Z = read_file(zp, conv)
    _, I = read_file(ip, conv)
    rows = []  # checks

    def chk(name, claimed, got, ok, where=''):
        rows.append((name, claimed, got, 'pass' if ok else 'FAIL', where))

    # controls first
    c_self = [compare(X, X, lang, conv) for X in (Z, I)]
    ok = all(all(s[3] is False for s in c[1]) for c in c_self)
    chk('control self-comparison zero mismatches', 0, sum(s[3] for c in c_self for s in c[1]), ok)
    cov, sites = compare(Z, I, lang, conv)
    cov2, sites2 = compare(I, Z, lang, conv)
    m1 = margin_hash(strata_of(sites))
    m2 = margin_hash(strata_of(sites2))
    chk('control reader exchange pooled margins', 'equal', f'{m1[:8]} {m2[:8]}', m1 == m2)
    chk('control brute-force null equals convolution', True, brute_check(), brute_check())
    t = tally(sites)
    chk('control pmf sums to 1', 1, float(upper(t['dist'], t['den'], 0)), upper(t['dist'], t['den'], 0) == 1)
    mean = sum(Fraction(x * w, t['den']) for x, w in t['dist'].items())
    chk('control convolution mean equals sum of stratum means', fmt(t['E'], 6), fmt(mean, 6), mean == t['E'])
    # coverage
    for nm, key, got in (('keys', 'keys_ab', cov['keys_ab']), ('nounique', 'nounique', cov['nounique']),
                         ('unequal', 'unequal', cov['unequal']), ('equal', 'equal', cov['equal']),
                         ('positions', 'positions', cov['positions']), ('eligible', 'eligible', cov['eligible'])):
        chk('coverage ' + nm, CLAIM[nm], got, got == CLAIM[nm])
    res = {}
    for nm, lg in (('pool', None), ('A', 'A'), ('B', 'B')):
        tt = tally(sites, lg)
        res[nm] = tt
        c = CLAIM[nm]
        chk(f'{nm} bench mismatches', c[0], tt['xb'], tt['xb'] == c[0])
        chk(f'{nm} bench sites', c[1], tt['nb'], tt['nb'] == c[1])
        chk(f'{nm} plain mismatches', c[2], tt['xp'], tt['xp'] == c[2])
        chk(f'{nm} plain sites', c[3], tt['np'], tt['np'] == c[3])
        chk(f'{nm} expected bench mismatches (2dp)', f'{c[4]:.2f}', f"{float(tt['E']):.2f}", f"{float(tt['E']):.2f}" == f'{c[4]:.2f}')
        chk(f'{nm} upper p (3dp)', f'{c[5]:.3f}', f"{float(tt['p']):.3f}", f"{float(tt['p']):.3f}" == f'{c[5]:.3f}')
    st = res['pool']['strata']
    chk('strata count', CLAIM['strata'], len(st), len(st) == CLAIM['strata'])
    h = margin_hash(st)
    chk('margins hash', CLAIM['hash'][:12], h[:12], h == CLAIM['hash'])
    dist, den = res['pool']['dist'], res['pool']['den']
    crit = critical(dist, den)
    chk('critical count', CLAIM['crit'], crit, crit == CLAIM['crit'])
    size = upper(dist, den, crit)
    chk('exact size (3dp)', f"{CLAIM['size']:.3f}", fmt(size, 3), fmt(size, 3) == f"{CLAIM['size']:.3f}")
    pd, pden = convolve(st, 3)
    power = upper(pd, sum(pd.values()), crit)
    chk('power at threefold odds (3dp)', f"{CLAIM['power']:.3f}", fmt(power, 3), fmt(power, 3) == f"{CLAIM['power']:.3f}")
    # Monte Carlo (secondary)
    mc = {}
    for cm in ('randrange', 'random'):
        mc[cm] = mc_trials(dist, den, pd, pden, crit, cm)
    best = [cm for cm in mc if mc[cm] == (CLAIM['mc_null'], CLAIM['mc_plant'])]
    chk('MC calls null/plant (secondary, draw-dependent)', f"{CLAIM['mc_null']}/{CLAIM['mc_plant']}",
        ' ; '.join(f'{cm}:{mc[cm][0]}/{mc[cm][1]}' for cm in mc), bool(best))
    chk('MC size <= 16 of 200 and recovery >= 160 (gate)', '<=16,>=160', str(mc['randrange']),
        mc['randrange'][0] <= 16 and mc['randrange'][1] >= 160)

    with open(os.path.join(out, 'checks.csv'), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['check', 'claimed', 'recount', 'result', 'where'])
        w.writerows(rows)
    with open(os.path.join(out, 'coverage.csv'), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['step', 'count'])
        for k, v in cov.items():
            if k != 'nounique_list':
                w.writerow([k, v])
    with open(os.path.join(out, 'strata.csv'), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['page', 'initial', 'lang', 'bench', 'plain', 'mismatches', 'bench_mismatches'])
        for (pg, ini), v in sorted(st.items()):
            w.writerow([pg, ini, v[4], v[0], v[1], v[2], v[3]])
    with open(os.path.join(out, 'sites.csv'), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['page', 'locus', 'class', 'initial', 'mismatch', 'zl_line', 'it_line'])
        for pg, bench, ini, mm, lg, k, ln in sites:
            w.writerow([pg, k[1], 'bench' if bench else 'plain', int(ini), int(mm), ln[0], ln[1]])
    with open(os.path.join(out, 'tails.csv'), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['x', 'null_upper_tail', 'threefold_upper_tail'])
        for x in range(0, max(dist) + 1):
            w.writerow([x, fmt(upper(dist, den, x), 6), fmt(upper(pd, sum(pd.values()), x), 6)])
    for k, a, b, la, lb in cov.get('nounique_list', []):
        print('nounique', k, 'ZL', a, 'IT', b, 'line', la, lb)
    bad = [r for r in rows if r[3] == 'FAIL']
    print(cname, 'checks', len(rows), 'fail', len(bad))
    for r in rows:
        print(*r, sep=' | ')


if __name__ == '__main__':
    main()
