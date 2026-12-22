"""T894: independent recount of T874's second-to-last m. Standard library only.
usage: t894_recount.py IVTFF_DIR OUT_DIR [--fros]   (--fros: exploratory, include the fRos page)"""
import sys, re, csv, itertools, hashlib, math, os
from fractions import Fraction

PAGE = re.compile(r'^<(f[0-9]+[rv][0-9]*)>\s*<!(.*)>')
LOCUS = re.compile(r'^<(f[0-9]+[rv][0-9]*)\.([0-9]+),([^>]*)>\s*(.*)$')
FOLIO = re.compile(r'^<(f[A-Za-z0-9]+)>\s*<!(.*)>')


MODE = {'norm': 'strict'}


def normalize(t):
    m = MODE['norm']
    if m == 'strict':
        return t
    if m in ('firstany', 'secondany'):
        i = 1 if m == 'firstany' else 2
        t = re.sub(r'\[([^:\[\]]*(?:\{[^}]*\})?[^:\[\]]*):([^\[\]]*)\]', lambda g: g.group(i), t)
        return re.sub(r'\{([a-z]+)\}', r'\1', t)
    t = re.sub(r'\{([a-z]+)\}', r'\1', t)
    if m == 'brace':
        return t
    if m == 'first':
        return re.sub(r'\[([a-z]+):([a-z]+)\]', r'\1', t)
    if m == 'second':
        return re.sub(r'\[([a-z]+):([a-z]+)\]', r'\2', t)
    if m in ('firstany', 'secondany'):
        i = 1 if m == 'firstany' else 2
        return re.sub(r'\[([^:\[\]]*):([^:\[\]]*)\]', lambda g: g.group(i), t)
    raise ValueError(m)


def clean_split(text):
    """-> (tokens, has_gap) where has_gap means a comma or a drawing gap mark was present."""
    gap = ',' in text or '<->' in text or '<~>' in text
    t = re.sub(r'<!.*?>', ' ', text)
    t = normalize(t)
    t = t.replace('<->', '.').replace('<~>', '.').replace(',', '.')
    t = re.sub(r'<[^>]*>', ' ', t)
    toks = [w for w in re.split(r'[.\s]+', t) if w]
    return toks, gap


def qualify(toks):
    return len(toks) >= 4 and all(re.fullmatch(r'[a-z]+', w) for w in toks)


def interior(toks):
    return toks[1:-1]


def load(path, with_fros=False):
    """yield dicts per qualifying line: file, lineno, page, num, toks, gap"""
    out = []
    page = None
    ok = False
    with open(path, encoding='utf-8', errors='strict') as f:
        for ln, raw in enumerate(f, 1):
            raw = raw.rstrip('\n')
            m = FOLIO.match(raw)
            if m:
                name, tags = m.group(1), m.group(2)
                lang = re.search(r'\$L=(\S+)', tags)
                numeric = re.fullmatch(r'f[0-9]+[rv][0-9]*', name) is not None
                ok = lang is not None and lang.group(1) in ('A', 'B') and (numeric or (with_fros and name == 'fRos'))
                page = name
                continue
            m = LOCUS.match(raw)
            if not m or not ok:
                if m is None and with_fros and ok is False:
                    pass
                continue
            if not with_fros and m.group(1) != page:
                continue
            ltype = m.group(3)
            if len(ltype) < 2 or ltype[1] != 'P':
                continue
            toks, gap = clean_split(m.group(4))
            out.append(dict(file=os.path.basename(path), lineno=ln, page=m.group(1), num=int(m.group(2)),
                            toks=toks, gap=gap, ok=qualify(toks)))
    return out


def load_fros(path):
    out = []
    page = None; ok = False
    with open(path, encoding='utf-8') as f:
        for ln, raw in enumerate(f, 1):
            raw = raw.rstrip('\n')
            m = FOLIO.match(raw)
            if m:
                page = m.group(1)
                lang = re.search(r'\$L=(\S+)', m.group(2))
                ok = page == 'fRos' and lang is not None and lang.group(1) in ('A', 'B')
                continue
            if not ok:
                continue
            m = re.match(r'^<(fRos)\.([0-9]+),([^>]*)>\s*(.*)$', raw)
            if m and len(m.group(3)) > 1 and m.group(3)[1] == 'P':
                toks, gap = clean_split(m.group(4))
                out.append(dict(file=os.path.basename(path), lineno=ln, page='fRos', num=int(m.group(2)),
                                toks=toks, gap=gap, ok=qualify(toks)))
    return out


def tail_float(ps, x):
    dist = [1.0]
    for p in ps:
        if p == 0:
            continue
        new = [0.0] * (len(dist) + 1)
        for i, d in enumerate(dist):
            new[i] += d * (1 - p)
            new[i + 1] += d * p
        dist = new
    return math.fsum(dist[x:]), dist


def tail_exact(ps, x):
    dist = [Fraction(1)]
    for p in ps:
        if p == 0:
            continue
        new = [Fraction(0)] * (len(dist) + 1)
        for i, d in enumerate(dist):
            new[i] += d * (1 - p)
            new[i + 1] += d * p
        dist = new
    return sum(dist[x:])


def brute(lines):
    """exact P(X>=.) distribution by enumerating permutations of each line's interior; lines: list of interior lists"""
    dist = {0: Fraction(1)}
    for words in lines:
        perms = list(itertools.permutations(range(len(words))))
        cnt = {}
        for p in perms:
            v = 1 if words[p[-1]].endswith('m') else 0
            cnt[v] = cnt.get(v, 0) + 1
        nd = {}
        for x, d in dist.items():
            for v, c in cnt.items():
                nd[x + v] = nd.get(x + v, 0) + d * Fraction(c, len(perms))
        dist = nd
    return dist


def stats(lines):
    ps = []; X = 0; interior_m = 0; slots = 0; n_lines = 0
    for r in lines:
        iw = interior(r['toks'])
        n = len(iw); k = sum(w.endswith('m') for w in iw)
        X += iw[-1].endswith('m')
        interior_m += k; slots += n; n_lines += 1
        ps.append(Fraction(k, n))
    return dict(lines=n_lines, X=X, interior_m=interior_m, interior_slots=slots,
                earlier_m=interior_m - X, earlier_slots=slots - n_lines, ps=ps)


def controls(outdir):
    rows = []
    def chk(name, got, want):
        rows.append((name, repr(got), repr(want), 'pass' if got == want else 'FAIL'))
    toks, gap = clean_split('ab.cd<->ef,gh<~>ij<$>')
    chk('split on . <-> , <~>', toks, ['ab', 'cd', 'ef', 'gh', 'ij']); chk('gap flag', gap, True)
    toks, gap = clean_split('<%>ab.cd.ef.gm<$>')
    chk('no gap, markers dropped', (toks, gap), (['ab', 'cd', 'ef', 'gm'], False))
    chk('three tokens excluded', qualify(['a', 'b', 'c']), False)
    chk('four tokens ok', qualify(['a', 'b', 'c', 'd']), True)
    chk('? excludes line', qualify(['ab', 'c?', 'd', 'e']), False)
    chk('bracket excludes line', qualify(['ab', '[a:o]x', 'd', 'e']), False)
    chk('interior removes edges', interior(['am', 'bm', 'cm', 'dm']), ['bm', 'cm'])
    toks, _ = clean_split('<!corr?>ab.cd.<!S>ef.gh<$>')
    chk('comments dropped', toks, ['ab', 'cd', 'ef', 'gh'])
    toy = [dict(toks=['x', 'am', 'b', 'c', 'y']), dict(toks=['x', 'bm', 'am', 'c', 'y']), dict(toks=['x', 'q', 'am', 'y'] + ['z'])]
    s = stats(toy)
    chk('toy X, interior m, lines, earlier slots', (s['X'], s['interior_m'], s['lines'], s['earlier_slots']), (0, 4, 3, 6))
    toy3 = stats([dict(toks=['x', 'a', 'bm', 'y']), dict(toks=['x', 'bm', 'a', 'y'])])
    chk('toy X counts only the last interior word', (toy3['X'], toy3['interior_m']), (1, 2))
    # brute force vs convolution
    toy2 = [['am', 'b', 'c'], ['am', 'bm', 'c', 'd'], ['am', 'b'], ['b', 'c', 'dm'], ['xm', 'ym', 'z']]
    d = brute(toy2)
    ps = [Fraction(sum(w.endswith('m') for w in l), len(l)) for l in toy2]
    ok = True
    for x in range(0, 6):
        bt = sum(v for kx, v in d.items() if kx >= x)
        ok &= bt == tail_exact(ps, x)
        ok &= abs(float(bt) - tail_float([float(p) for p in ps], x)[0]) < 1e-12
    chk('convolution == permutation enumeration (tail x=0..5)', ok, True)
    # mutation: keeping last word as target
    mut = sum(r['toks'][-1].endswith('m') for r in [dict(toks=['x', 'a', 'b', 'cm']), dict(toks=['x', 'am', 'b', 'c'])])
    chk('mutant (last word as target) differs from rule', (mut, stats([dict(toks=['x', 'a', 'b', 'cm']), dict(toks=['x', 'am', 'b', 'c'])])['X']), (1, 0))
    with open(os.path.join(outdir, 'controls.csv'), 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['control', 'got', 'expected', 'result']); w.writerows(rows)
    return all(r[3] == 'pass' for r in rows), rows


def hash_variants(lines):
    """lines: qualifying line dicts. Try reprs of sorted ((page, number), 1, n-1, k)."""
    res = {}
    for numtype in ('int', 'str'):
        for ntype in ('total', 'interior'):
            tup = []
            for r in lines:
                n_tot = len(r['toks']); iw = interior(r['toks'])
                k = sum(w.endswith('m') for w in iw)
                num = r['num'] if numtype == 'int' else str(r['num'])
                n = n_tot if ntype == 'total' else len(iw)
                tup.append(((r['page'], num), 1, n - 1, k))
            tup.sort()
            for form, s in (('repr', repr(tup)), ('str', str(tup)), ('lines', '\n'.join(repr(t) for t in tup)),
                            ('lines+nl', '\n'.join(repr(t) for t in tup) + '\n')):
                res[(numtype, ntype, form)] = hashlib.sha256(s.encode('utf-8')).hexdigest()
    return res


def main():
    ivtff, outdir = sys.argv[1], sys.argv[2]
    with_fros = '--fros' in sys.argv
    for a in sys.argv:
        if a.startswith('--norm='):
            MODE['norm'] = a[7:]
    os.makedirs(outdir, exist_ok=True)
    okc, crows = controls(outdir)
    for r in crows:
        print('control', r[3], r[0])
    if not okc:
        print('CONTROL FAILED; not scoring'); sys.exit(2)
    suffix = ('_fros' if with_fros else '') + ('' if MODE['norm'] == 'strict' else '_' + MODE['norm'])
    want = {('ZL3b', 'all'): (68, 3580, 157, 20770, 38.42688, 1.351444144e-07),
            ('IT2a', 'all'): (72, 3763, 176, 21443, 42.25305, 2.762336794e-07),
            ('ZL3b', 'clean'): (32, 1689, 61, 8599, 20.08770, 0.001289954858),
            ('IT2a', 'clean'): (61, 3162, 130, 18073, 34.09333, 2.043382011e-07)}
    pre = {'ZL3b': (3580, 225, '2625dc8238224c4678e96c5664c7ecd0fed001babdb87bf663ee2cf963967d0c'),
           'IT2a': (3763, 248, 'ba1e7f304d05e6b4027b7c1034d6b18b727f7b884b17d7cdf47c12cde3eed98a')}
    checks = []; cases = []; hashrows = []
    def sig3(x):
        return float('%.3g' % x)
    for rd in ('ZL3b', 'IT2a'):
        path = os.path.join(ivtff, rd + '-n.txt')
        recs = load(path, with_fros)
        if with_fros and rd == 'ZL3b':
            recs += load_fros(path)
        good = [r for r in recs if r['ok']]
        for sample in ('all', 'clean'):
            ls = good if sample == 'all' else [r for r in good if not r['gap']]
            s = stats(ls)
            ps = s['ps']
            expX = float(sum(ps))
            tf, _ = tail_float([float(p) for p in ps], s['X'])
            if rd == 'ZL3b' and sample == 'all' and not with_fros:
                te = tail_exact(ps, s['X'])
                checks.append((rd, sample, 'exact-fraction tail vs float', '%.6g' % float(te), '%.6g' % tf,
                               'pass' if abs(float(te) - tf) / tf < 1e-9 else 'fail', ''))
            w = want[(rd, sample)]
            got = dict(X=s['X'], lines=s['lines'], earlier_m=s['earlier_m'], earlier_slots=s['earlier_slots'], expected_X=expX, upper_p=tf)
            names = ['X', 'lines', 'earlier_m', 'earlier_slots']
            for nme, wv in zip(names, w[:4]):
                checks.append((rd, sample, nme, got[nme], wv, 'pass' if got[nme] == wv else 'FAIL', ''))
            rate_p = s['X'] / s['lines']; rate_e = s['earlier_m'] / s['earlier_slots']
            checks.append((rd, sample, 'penultimate_rate (4 s.f.)', '%.4g' % rate_p, '%.4g' % (w[0] / w[1]), 'pass' if '%.4g' % rate_p == '%.4g' % (w[0] / w[1]) else 'FAIL', ''))
            checks.append((rd, sample, 'earlier_rate (3 s.f.)', '%.3g' % rate_e, '%.3g' % (w[2] / w[3]), 'pass' if '%.3g' % rate_e == '%.3g' % (w[2] / w[3]) else 'FAIL', ''))
            checks.append((rd, sample, 'expected_X (3 s.f.)', '%.3g' % expX, '%.3g' % w[4], 'pass' if sig3(expX) == sig3(w[4]) else 'FAIL', ''))
            checks.append((rd, sample, 'upper_p (3 s.f.)', '%.3g' % tf, '%.3g' % w[5], 'pass' if sig3(tf) == sig3(w[5]) else 'FAIL', ''))
            checks.append((rd, sample, 'positive (p<=.05)', int(tf <= .05), 1, 'pass' if tf <= .05 else 'FAIL', ''))
            if sample == 'all':
                hv = hash_variants(ls)
                tgt = pre[rd]
                tot_m = s['interior_m']
                checks.append((rd, sample, 'preflight lines', s['lines'], tgt[0], 'pass' if s['lines'] == tgt[0] else 'FAIL', ''))
                checks.append((rd, sample, 'preflight interior m', tot_m, tgt[1], 'pass' if tot_m == tgt[1] else 'FAIL', ''))
                match = [k for k, v in hv.items() if v == tgt[2]]
                checks.append((rd, sample, 'preflight sha256', ';'.join('/'.join(m) for m in match) or 'none of %d variants' % len(hv), tgt[2][:16], 'pass' if match else 'FAIL', ''))
                for r in ls:
                    iw = interior(r['toks'])
                    cases.append((rd, r['file'], r['lineno'], r['page'], r['num'], len(r['toks']), len(iw),
                                  sum(x.endswith('m') for x in iw), int(iw[-1].endswith('m')), int(r['gap'])))
    sfx = suffix
    with open(os.path.join(outdir, 'checks%s.csv' % sfx), 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['reading', 'sample', 'check', 'recount', 'recorded', 'result', 'note']); w.writerows(checks)
    with open(os.path.join(outdir, 'lines%s.csv' % sfx), 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['reading', 'file', 'file_line', 'page', 'number', 'tokens', 'interior', 'interior_m', 'target_m', 'has_gap'])
        w.writerows(cases)
    for c in checks:
        print(*c, sep=' | ')


main()
