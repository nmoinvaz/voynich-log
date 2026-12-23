import sys, re, os, csv, random, itertools, hashlib
from fractions import Fraction
from math import comb
from collections import defaultdict, Counter

PAGE_OK = re.compile(r'f[0-9]+[rv]')
LOCUS = re.compile(r'^<([^.>]+)\.[^,>]*,([^>]*)>\s*(.*)$')
COMMENT = re.compile(r'<![^>]*>')
TAG = re.compile(r'<[^>]*>')
ALT = re.compile(r'\[([^\[\]:]*)(?::[^\[\]]*)?\]')
HIGH = re.compile(r'@[0-9]+;')


def units(raw, conv):
    end = '<$>' in raw
    t = COMMENT.sub('', raw)
    t = TAG.sub('', t)
    while True:
        n = ALT.sub(r'\1', t)
        if n == t:
            break
        t = n
    t = t.replace('{', '').replace('}', '')
    t = HIGH.sub('#', t)
    t = re.sub(r"[.,\s]", '', t)
    if conv == 'own':
        t = t.replace("'", '')
    return t, end


def load(path, conv):
    pages = defaultdict(list)
    order = []
    with open(path, encoding='utf-8') as fh:
        for ln, line in enumerate(fh, 1):
            line = line.rstrip('\n')
            if not line or line.startswith('#'):
                continue
            m = LOCUS.match(line)
            if not m:
                continue
            page, typ, body = m.groups()
            if not typ[1:2] == 'P' and not typ.startswith('P'):
                pass
            if 'P' != typ.lstrip('@+*=&')[:1]:
                continue
            if page not in pages:
                order.append(page)
            u, end = units(body, conv)
            pages[page].append((ln, len(u), '?' in u, end))
    return pages, order


def cells_of(pages, order, mutate=False):
    rows = []
    for page in order:
        if not PAGE_OK.fullmatch(page) or page in ('f101r', 'f101v'):
            continue
        recs = pages[page]
        n = len(recs)
        if n < 8:
            continue
        k = n // 3 if mutate else n // 4
        for i, (ln, L, q, end) in enumerate(recs):
            if L == 0:
                continue
            pos = 'top' if i < k else ('bottom' if i >= n - k else 'middle')
            rows.append((page, (L - 1) // 10, int(end), pos, int(q), ln))
    return rows


def strata(rows):
    c = defaultdict(lambda: [0, 0, 0, 0])
    for page, band, end, pos, q, ln in rows:
        s = c[(page, band, end)]
        if pos == 'middle':
            s[1] += 1
        else:
            s[0] += 1
        s[2] += q
        if pos != 'middle':
            s[3] += q
    return c


def informative(c):
    return {k: v for k, v in c.items() if v[0] > 0 and v[1] > 0 and 0 < v[2] < v[0] + v[1]}


def dist(inf, tilt=1):
    poly = [1]
    for (a, b, d, _) in inf.values():
        w = [comb(a, x) * comb(b, d - x) * tilt ** x if 0 <= d - x <= b else 0 for x in range(a + 1)]
        new = [0] * (len(poly) + a)
        for i, p in enumerate(poly):
            if p:
                for j, wj in enumerate(w):
                    if wj:
                        new[i + j] += p * wj
        poly = new
    tot = sum(poly)
    return [Fraction(p, tot) for p in poly]


def tail(pr, x):
    return sum(pr[x:], Fraction(0))


def stats(rows):
    c = strata(rows)
    inf = informative(c)
    d0 = dist(inf)
    X = sum(v[3] for v in inf.values())
    exp = sum(Fraction(v[2] * v[0], v[0] + v[1]) for v in inf.values())
    cutoff = next(x for x in range(len(d0) + 1) if tail(d0, x) <= Fraction(5, 100)) if tail(d0, len(d0) - 1) <= Fraction(5, 100) else None
    return c, inf, d0, X, exp, cutoff


def f5(x, n):
    return f'{float(x):.{n}f}'


def main():
    dl, out = sys.argv[1], sys.argv[2]
    conv = sys.argv[3] if len(sys.argv) > 3 else 't442'
    os.makedirs(out, exist_ok=True)
    ctl = []
    # C1
    def synth(flags):
        return [(0, 5 if i != 4 else 0, bool(i in flags), False) for i in range(9)]
    ok = True
    for fl in itertools.combinations([0, 1, 2, 3, 5, 6, 7, 8], 3):
        for rev in (False, True):
            recs = synth(set(fl))
            if rev:
                recs = recs[::-1]
            pages = {'f1r': recs}
            rows = cells_of(pages, ['f1r'])
            got = sum(r[4] for r in rows if r[3] != 'middle')
            idx = [i for i in range(9) if (recs[i][2])]
            want = sum(1 for i in idx if i < 2 or i >= 7)
            ok &= got == want
    ctl.append(('C1', 'quarter placement on 9-record page, 56 placements x2', ok))
    # C2
    rnd = random.Random(1143)
    ok = True
    for _ in range(200):
        inf = {}
        for j in range(rnd.randint(1, 4)):
            a, b = rnd.randint(1, 4), rnd.randint(1, 4)
            d = rnd.randint(1, a + b - 1)
            inf[j] = [a, b, d, 0]
        pr = dist(inf)
        cnt = Counter()
        tot = 0
        for fl in itertools.product(*[list(itertools.combinations(range(v[0] + v[1]), v[2])) for v in inf.values()]):
            x = sum(sum(1 for i in f if i < v[0]) for f, v in zip(fl, inf.values()))
            cnt[x] += 1
            tot += 1
        ok &= all(pr[x] == Fraction(cnt[x], tot) for x in range(len(pr)))
    ctl.append(('C2', 'convolution equals enumeration on 200 random cell sets', ok))
    # C3
    ctl_pass = all(c[2] for c in ctl)
    with open(os.path.join(out, 'controls.csv'), 'w') as fh:
        fh.write('control,description,passed\n')
        for c in ctl:
            fh.write(f'{c[0]},{c[1]},{int(c[2])}\n')
    if not ctl_pass:
        print('control failed'); sys.exit(1)

    res = {}
    cnt_rows = []
    for name, fn in (('ZL3b', 'ZL3b-n.txt'), ('IT2a', 'IT2a-n.txt')):
        pages, order = load(os.path.join(dl, 'ivtff', fn), conv)
        rows = cells_of(pages, order)
        c, inf, d0, X, exp, cutoff = stats(rows)
        # C3 mutation
        rm = cells_of(pages, order, mutate=True)
        Xm = stats(rm)[3]
        ctl.append(('C3-' + name, f'mutated quarter moves X from {X} to {Xm}', Xm != X))
        full_pages = len({r[0] for r in rows})
        cnt = {}
        for lab, sel in (('full', lambda r: True), ('informative', None)):
            if sel:
                rr = rows
            else:
                keys = set(inf)
                rr = [r for r in rows if (r[0], r[1], r[2]) in keys]
            pos = Counter(r[3] for r in rr)
            fl = Counter(r[3] for r in rr if r[4])
            cnt[lab] = dict(pages=len({r[0] for r in rr}), cells=len({(r[0], r[1], r[2]) for r in rr}),
                            top=pos['top'], middle=pos['middle'], bottom=pos['bottom'], n=len(rr),
                            ftop=fl['top'], fmid=fl['middle'], fbot=fl['bottom'], fn=sum(fl.values()))
        p = tail(d0, X)
        dp = dist(inf, 3)
        res[name] = dict(rows=rows, inf=inf, d0=d0, X=X, exp=exp, cutoff=cutoff, p=p, cnt=cnt,
                         power=tail(dp, cutoff), nullsize=tail(d0, cutoff), pm1=tail(d0, X - 1))
        for lab in cnt:
            cnt_rows.append([name, lab] + list(cnt[lab].values()))
    with open(os.path.join(out, 'controls.csv'), 'a') as fh:
        for c in ctl[2:]:
            fh.write(f'{c[0]},{c[1]},{int(c[2])}\n')
    with open(os.path.join(out, 'counts.csv' if conv == 't442' else f'counts_{conv}.csv'), 'w', newline='') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(['file', 'sample', 'pages', 'cells', 'top', 'middle', 'bottom', 'lines', 'top_flags', 'middle_flags', 'bottom_flags', 'flags'])
        w.writerows(cnt_rows)
        w.writerow([])
        w.writerow(['file', 'X', 'expected', 'cutoff', 'upper_p', 'p_X_minus_1', 'null_size_at_cutoff', 'power_3x'])
        for name, r in res.items():
            w.writerow([name, r['X'], f5(r['exp'], 6), r['cutoff'], f5(r['p'], 9), f5(r['pm1'], 9), f5(r['nullsize'], 9), f5(r['power'], 9)])

    # Monte Carlo
    N = 200000
    mc = {}
    rnd = random.Random(1143)
    for name in ('ZL3b', 'IT2a'):
        r = res[name]
        specs = [(v[0], v[1], v[2]) for k, v in sorted(r['inf'].items())]
        sx = sx2 = hit = 0
        for _ in range(N):
            x = 0
            for a, b, d in specs:
                x += d - sum(1 for t in rnd.sample(range(a + b), d) if t >= a)
            sx += x; sx2 += x * x
            hit += x >= r['X']
        m = sx / N
        sd = (sx2 / N - m * m) ** .5
        ph = hit / N
        mc[name] = dict(mean=m, se_mean=sd / N ** .5, p=ph, se_p=(ph * (1 - ph) / N) ** .5)

    # checks
    checks = []
    def chk(item, name, got, want, kind, where):
        checks.append([name, item, kind, want, got, int(str(got) == str(want)), where])
    T = {
        'ZL3b': dict(full=dict(pages=162, cells=798, top=831, middle=1904, bottom=831, n=3566, ftop=20, fmid=25, fbot=20, fn=65),
                     informative=dict(pages=33, cells=42, top=154, middle=345, bottom=115, n=614, ftop=19, fmid=21, fbot=16, fn=56),
                     X=35, cutoff=33, exp='25.91', p='0.00666', null='0.02888', power='0.97046'),
        'IT2a': dict(full=dict(pages=162, cells=815, top=831, middle=1903, bottom=831, n=3565, ftop=12, fmid=15, fbot=15, fn=42),
                     informative=dict(pages=25, cells=29, top=79, middle=173, bottom=57, n=309, ftop=12, fmid=14, fbot=11, fn=37),
                     X=23, cutoff=23, exp='17.42', p='0.03482', null='0.03482', power='0.89316'),
    }
    for name in ('ZL3b', 'IT2a'):
        r, t = res[name], T[name]
        where = {}
        for lab in ('full', 'informative'):
            for k, want in t[lab].items():
                chk(f'{lab}.{k}', name, r['cnt'][lab].get(k) if k != 'n' else r['cnt'][lab]['n'], want, 'exact', '')
        chk('X', name, r['X'], t['X'], 'exact', '')
        chk('cutoff', name, r['cutoff'], t['cutoff'], 'exact', '')
        chk('expected(2dp)', name, f5(r['exp'], 2), t['exp'], 'draw-free', '')
        chk('upper_p(5dp)', name, f5(r['p'], 5), t['p'], 'draw-free', '')
        chk('null_size(5dp)', name, f5(r['nullsize'], 5), t['null'], 'draw-free', '')
        chk('power_3x(5dp)', name, f5(r['power'], 5), t['power'], 'draw-free', '')
        m = mc[name]
        for item, est, se, val in (('mc_expected', m['mean'], m['se_mean'], float(t['exp'])),
                                   ('mc_p', m['p'], m['se_p'], float(t['p']))):
            ok = abs(est - val) <= 3 * se + (0.005 if item == 'mc_expected' else 0.000005)
            checks.append([name, item, 'draw-based', val, f'{est:.6f}+-{se:.6f}', int(ok), ''])
        for item, est, se, val in (('mc_self_expected', m['mean'], m['se_mean'], float(r['exp'])),
                                   ('mc_self_p', m['p'], m['se_p'], float(r['p']))):
            checks.append([name, item, 'self', f'{val:.6f}', f'{est:.6f}+-{se:.6f}', int(abs(est - val) <= 3 * se), ''])
    suf = '' if conv == 't442' else '_' + conv
    with open(os.path.join(out, f'checks{suf}.csv'), 'w', newline='') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(['file', 'item', 'kind', 'expected', 'got', 'pass', 'failing_case'])
        for c in checks:
            if not c[5] and c[1] == 'full.cells':
                c[6] = 'ivtff/ZL3b-n.txt:1187; ivtff/ZL3b-n.txt:2152; ivtff/ZL3b-n.txt:4832 (apostrophe dropped)'
            w.writerow(c)
    it = res['IT2a']
    print(conv, 'fails:', [(c[0], c[1], c[3], c[4]) for c in checks if not c[5]])
    print('IT2a p', float(it['p']), 'p(X>=22)', float(it['pm1']), 'cutoff', it['cutoff'])
    with open(os.path.join(out, f'cellrows{suf}.csv'), 'w', newline='') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(['file', 'page', 'band', 'end', 'outer', 'middle', 'flagged', 'outer_flagged', 'informative'])
        for name in ('ZL3b', 'IT2a'):
            inf = res[name]['inf']
            for k, v in sorted(strata(res[name]['rows']).items()):
                w.writerow([name, k[0], k[1], k[2], v[0], v[1], v[2], v[3], int(k in inf)])

if __name__ == '__main__':
    main()
