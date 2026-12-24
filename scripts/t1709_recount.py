"""T1709: independent recount of T850 from ivtff only (stdlib).
usage: python3 -I -B t1709_recount.py DL OUT [ignored...]
"""
import sys, re, os, random, itertools, csv
from fractions import Fraction
from math import sqrt

DL = None
OUT = None
for a in sys.argv[1:]:
    pass
args = [a for a in sys.argv[1:]]
DL, OUT = args[0], args[1]
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(OUT, exist_ok=True)

HDR = re.compile(r'^<(f[^.>\s]+)>\s*<!(.*)>')
LINE = re.compile(r'^<(f[^.>\s]+)\.([^,>\s]+),([@+*=&])P(\w*)>\s*(.*)$')
TAG = re.compile(r'<[^>]*>')
ALT = re.compile(r'\[([^\]:]*):([^\]]*)\]')
BRACE = re.compile(r'\{([^}]*)\}')
UNIT = re.compile(r'c[tkpf]h|ch|sh|.')

def read(name):
    pages = {}
    order = []
    lines = []
    for raw in open(os.path.join(DL, 'ivtff', name), encoding='utf-8'):
        raw = raw.rstrip('\n')
        if raw.startswith('#'):
            continue
        m = HDR.match(raw)
        if m:
            f = dict(re.findall(r'\$(\w)=(\w)', m.group(2)))
            pages[m.group(1)] = f
            order.append(m.group(1))
            continue
        m = LINE.match(raw)
        if m:
            lines.append((m.group(1), m.group(2), m.group(5)))
    return pages, lines

def glyphs(text, U, B, A, E, Q, P, J):
    t = TAG.sub('.', text)
    t = ALT.sub(lambda m: m.group(1) if A == 0 else m.group(2), t)
    t = BRACE.sub(lambda m: '' if B == 0 else m.group(1), t)
    t = re.sub(r'@\d+;', 'X' if E else '', t)
    t = t.replace('?', 'Q' if Q else '').replace("'", 'P' if P else '')
    chunks = [c for c in re.split(r'[.,\s]+', t) if c]
    if J:
        chunks = [''.join(chunks)]
    n = 0
    for chunk in chunks:
        n += len(UNIT.findall(chunk)) if U else len(chunk)
    return n

def paragraphs(pagemap, lines, var):
    """list of dicts: page, lens(list of all line glyph counts), mark(bool drawing)"""
    U, B, A, E, Q, P, J = var
    paras = []
    cur = None
    prev_end = True
    prevpage = None
    for page, loc, text in lines:
        if page == 'fRos' or pagemap.get(page, {}).get('L') not in ('A', 'B'):
            continue
        if page != prevpage:
            cur = None
            prev_end = True
            prevpage = page
        start = '<%>' in text
        end = '<$>' in text
        if start or prev_end or cur is None:
            cur = {'page': page, 'lens': [], 'mark': False}
            paras.append(cur)
        cur['lens'].append(glyphs(text, U, B, A, E, Q, P, J))
        if '<->' in text or '<~>' in text:
            cur['mark'] = True
        prev_end = end
    return paras

def interiors(paras):
    short = empty = 0
    keep = []
    for p in paras:
        inner = p['lens'][1:-1]
        if len(inner) < 4:
            short += 1
            continue
        if any(v == 0 for v in inner):
            empty += 1
            continue
        keep.append((p, inner))
    return keep, short, empty

def pairsum(v):
    return sum(abs(a - b) for a, b in zip(v, v[1:]))

def allpairs(v):
    return sum(abs(a - b) for a, b in itertools.combinations(v, 2))

def stats(samples):
    """samples: list of lists. returns pairs, Ssum, E(Fraction)"""
    npairs = sum(len(v) - 1 for v in samples)
    ssum = sum(pairsum(v) for v in samples)
    esum = sum(Fraction(2 * allpairs(v), len(v)) for v in samples)
    return npairs, ssum, esum

def fmt(fr, d):
    return f'{float(fr):.{d}f}'

def summary(samples):
    n, s, e = stats(samples)
    S = Fraction(s, n)
    Ex = e / n
    return n, S, Ex, 1 - S / Ex

def retained(inner, parity):
    return inner[parity::2]

def perm_p(samples, ndraw, rng):
    obs = sum(pairsum(v) for v in samples)
    hits = 0
    work = [list(v) for v in samples]
    for _ in range(ndraw):
        t = 0
        for w in work:
            rng.shuffle(w)
            t += pairsum(w)
        if t <= obs:
            hits += 1
    return hits, (1 + hits) / (ndraw + 1)

def build(name, pagemap, lines, var):
    paras = paragraphs(pagemap, lines, var)
    keep, short, empty = interiors(paras)
    return paras, keep, short, empty

def clear_set(keep, pagemap):
    return [(p, inner) for p, inner in keep
            if pagemap[p['page']].get('I') in ('T', 'S') and not p['mark']]

def analyse(name, pagemap, lines, var):
    paras, keep, short, empty = build(name, pagemap, lines, var)
    r = {'var': var, 'npara': len(keep), 'short': short, 'empty': empty}
    if keep:
        n, S, E, R = summary([i for _, i in keep])
        r['t841'] = (len(keep), n, fmt(S, 3), fmt(E, 3), f'{100*float(R):.2f}')
    cl = clear_set(keep, pagemap)
    r['clear_pages'] = len({p['page'] for p, _ in cl})
    if cl:
        n, S, E, R = summary([i for _, i in cl])
        r['t849'] = (r['clear_pages'], len(cl), n, fmt(S, 3), fmt(E, 3), f'{100*float(R):.2f}')
    for par in (0, 1):
        ret = [(p, retained(i, par)) for p, i in cl]
        ret = [(p, v) for p, v in ret if len(v) >= 4]
        r[f't850_{par}'] = ret
    return r, cl

def main():
    zpages, zlines = read('ZL3b-n.txt')
    ipages, ilines = read('IT2a-n.txt')
    readings = [('IT2a', ipages, ilines), ('ZL3b', zpages, zlines)]
    # page map for both: ZL3b
    pm = zpages
    for nm, pg, ln in readings:
        miss = {l[0] for l in ln} - set(pm)
        if miss:
            print('pages missing in ZL map', nm, sorted(miss)[:5])
    # variants grid
    rows = []
    results = {}
    for U in (1, 0):
        for B in (0, 1):
            for A in (0, 1):
                for E in (1, 0):
                  for Q in (1, 0):
                   for P in (0, 1):
                    for J in (0, 1):
                        var = (U, B, A, E, Q, P, J)
                        for nm, pg, ln in readings:
                            r, cl = analyse(nm, pm, ln, var)
                            results[(var, nm)] = (r, cl)
                            ret = r['t850_0']
                            n = sum(len(v) - 1 for _, v in ret)
                            if ret:
                                _, S, Ex, R = summary([v for _, v in ret])
                                t850 = (len({p['page'] for p, _ in ret}), len(ret), n, fmt(S, 3), fmt(Ex, 3), f'{100*float(R):.2f}')
                            else:
                                t850 = ()
                            rows.append([nm, 'U%d B%d A%d E%d Q%d P%d J%d' % var, r['npara'], r['short'], r['empty'],
                                         *r.get('t841', ()), '|', *r.get('t849', ()), '|', *t850])
    with open(os.path.join(OUT, 'variants.csv'), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['reading', 'variant', 't841_paras', 'short', 'empty', 'paras', 'pairs', 'S', 'E', 'R%', '|',
                    't849_pages', 'paras', 'pairs', 'S', 'E', 'R%', '|', 't850_pages', 'paras', 'pairs', 'S', 'E', 'R%'])
        w.writerows(rows)

    # anchors
    T841 = {'ZL3b': (258, 1628, '2.916', '4.411', '33.89', 452, 0), 'IT2a': (258, 1588, '2.936', '4.455', '34.10', 486, 0)}
    T849 = {'ZL3b': (23, 47, 341, '2.692', '3.507', '23.23'), 'IT2a': (23, 48, 339, '2.770', '3.535', '21.65')}
    T850 = {('IT2a', 0): (12, 18, 112, '2.911', '3.832', '24.05'), ('ZL3b', 0): (12, 18, 114, '2.816', '3.802', '25.93'),
            ('IT2a', 1): (12, 17, 100, '2.930', '3.591', '18.40'), ('ZL3b', 1): (12, 18, 108, '2.880', '3.523', '18.27')}

    order = []
    for U in (1, 0):
        for B in (0, 1):
            for A in (0, 1):
                for E in (1, 0):
                    for Q in (1, 0):
                        for P in (0, 1):
                            for J in (0, 1):
                                order.append((U, B, A, E, Q, P, J))

    def upstream(var, nm):
        """matches against T841 and T849 anchors only (T850 rows held out)."""
        r, _ = results[(var, nm)]
        a = T841[nm]
        c = (r['t841'] == (a[0], a[1], a[2], a[3], a[4]))
        c += (r['short'] == a[5]) + (r['empty'] == a[6])
        c += (r.get('t849') == T849[nm]) * 2
        return c

    def t850row(var, nm):
        r, _ = results[(var, nm)]
        ret = r['t850_0']
        n = sum(len(v) - 1 for _, v in ret)
        _, S, Ex, R = summary([v for _, v in ret])
        return (len({p['page'] for p, _ in ret}), len(ret), n, fmt(S, 3), fmt(Ex, 3), f'{100*float(R):.2f}')

    chosen = {}
    with open(os.path.join(OUT, 'loader.txt'), 'w') as f:
        for nm, _, _ in readings:
            chosen[nm] = max(order, key=lambda v: upstream(v, nm))
            f.write('%s chosen U%d B%d A%d E%d Q%d P%d J%d: upstream score %d of 5 (T841 row, short, empty, T849 row x2)\n'
                    % (nm, *chosen[nm], upstream(chosen[nm], nm)))
            f.write('  default U1 B0 A0 E1 Q1 P0 J0 score %d; T850 parity0 row under chosen %s target %s\n'
                    % (upstream((1, 0, 0, 1, 1, 0, 0), nm), t850row(chosen[nm], nm), T850[(nm, 0)]))
            tied = [v for v in order if upstream(v, nm) == upstream(chosen[nm], nm)]
            f.write('  variants tied at that score: %d; T850 row identical across them: %s\n'
                    % (len(tied), len({t850row(v, nm) for v in tied}) == 1))

    # primary analysis
    N_FINAL = 9999
    score_rows = []
    drawn = {}
    for nm, _, _ in readings:
        r, cl = results[(chosen[nm], nm)]
        for par in (0, 1):
            ret = r[f't850_{par}']
            samples = [v for _, v in ret]
            n, S, Ex, R = summary(samples)
            rng = random.Random(f'1709|final|{nm}|{par}')
            hits, p = perm_p(samples, N_FINAL, rng)
            score_rows.append([nm, par, len({p_['page'] for p_, _ in ret}), len(ret), n, fmt(S, 3), fmt(Ex, 3),
                               f'{100*float(R):.2f}', hits, f'{p:.4f}'])
            drawn[(nm, par)] = (len(ret), n, fmt(S, 3), fmt(Ex, 3), f'{100*float(R):.2f}', hits, p, ret)
    with open(os.path.join(OUT, 'score.csv'), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['reading', 'parity', 'pages', 'paragraphs', 'pairs', 'S', 'E', 'R%', 'hits_le_obs', 'p'])
        w.writerows(score_rows)
    # pairs
    with open(os.path.join(OUT, 'pairs.csv'), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['reading', 'parity', 'page', 'interior_n', 'retained_lens'])
        for nm, _, _ in readings:
            r, cl = results[(chosen[nm], nm)]
            for par in (0, 1):
                for (p, v) in r[f't850_{par}']:
                    w.writerow([nm, par, p['page'], len(p['lens']) - 2, ' '.join(map(str, v))])

    # structural check: retained positions never adjacent
    adj_ok = True
    for nm, _, _ in readings:
        r, cl = results[(chosen[nm], nm)]
        for p, i in cl:
            for par in (0, 1):
                idx = list(range(len(i)))[par::2]
                if any(b - a < 2 for a, b in zip(idx, idx[1:])):
                    adj_ok = False

    # gate
    N_TR, N_PERM = 100, 999
    gate_rows = []
    gate = {}
    for nm, _, _ in readings:
        r, cl = results[(chosen[nm], nm)]
        elig = [sorted(i) for p, i in cl if len(retained(i, 0)) >= 4]
        for arm in (0, 1, 2):
            calls = 0
            for tr in range(1, N_TR + 1):
                rng = random.Random(f'1709|gate|{nm}|{arm}|{tr}')
                samples = []
                for vals in elig:
                    n = len(vals)
                    if arm == 0:
                        sc = [rng.gauss(0, 1) for _ in range(n)]
                    elif arm == 1:
                        e = [rng.gauss(0, 1) for _ in range(n + 1)]
                        sc = [e[i + 1] + e[i] for i in range(n)]
                    else:
                        e = [rng.gauss(0, 1) for _ in range(n)]
                        sg = rng.choice((-1, 1))
                        sc = [e[i] + 3 * sg * i / (n - 1) for i in range(n)]
                    rank = sorted(range(n), key=lambda i: sc[i])
                    seq = [0] * n
                    for k, pos in enumerate(rank):
                        seq[pos] = vals[k]
                    samples.append(seq[0::2])
                _, S, Ex, R = summary(samples)
                prng = random.Random(f'1709|gateperm|{nm}|{arm}|{tr}')
                hits, p = perm_p(samples, N_PERM, prng)
                if p <= 0.05 and R >= Fraction(1, 10):
                    calls += 1
            gate[(nm, arm)] = calls
            gate_rows.append([nm, ['independent', 'one-step', 'slow plant'][arm], calls, N_TR])
    with open(os.path.join(OUT, 'gate.csv'), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['reading', 'arm', 'calls', 'trials'])
        w.writerows(gate_rows)

    # blind.csv
    def ref(f, tok):
        for ln_no, line in enumerate(open(os.path.join(ROOT, 'results', f, 'README.md')), 1):
            if tok in line:
                return f'results/{f}/README.md:{ln_no}'
        return f'results/{f}/README.md:0'

    blind = []
    def exact(row, key, mine, target, src):
        blind.append([row, key, mine, target, 'exact', 'pass' if str(mine) == str(target) else 'fail', src])
    def pooled(p_hits_t, n_t, p_hits_o, n_o):
        pb = (p_hits_t + p_hits_o + 1) / (n_t + n_o + 2)
        return sqrt(pb * (1 - pb) / n_t)
    for nm in ('IT2a', 'ZL3b'):
        for par in (0, 1):
            npar, npairs, S, Ex, R, hits, p, ret = drawn[(nm, par)]
            pages = len({p_['page'] for p_, _ in ret})
            t = T850[(nm, par)]
            src = ref('t850', f'| {nm} | {1 if par == 0 else 2} |')
            tag = f'T850 {nm} parity{par}' + (' (deciding)' if par == 0 else ' (descriptive)')
            exact(tag, 'pages', pages, t[0], src)
            exact(tag, 'paragraphs', npar, t[1], src)
            exact(tag, 'pairs', npairs, t[2], src)
            exact(tag, 'S', S, t[3], src)
            exact(tag, 'E', Ex, t[4], src)
            exact(tag, 'reduction%', R, t[5], src)
            # p: both at floor (target all 9,999 permutations larger)
            se = pooled(0, 9999, hits, 9999)
            tol = 4 * sqrt(2) * se + 0.00005
            blind.append([tag, 'p', f'{p:.4f}', '0.0001', f'tol {tol:.5f}',
                          'pass' if abs(p - 0.0001) <= tol else 'fail', src])
    for nm in ('IT2a', 'ZL3b'):
        tg = {'IT2a': (2, 0, 99), 'ZL3b': (4, 0, 100)}[nm]
        for arm, (aname, t) in enumerate(zip(['independent', 'one-step', 'slow plant'], tg)):
            mine = gate[(nm, arm)]
            if t in (0, 100) or mine in (0, 100):
                pb = (t + mine + 1) / (202)
                se_t = se_o = sqrt(pb * (1 - pb) / 100)
            else:
                se_t = sqrt(t / 100 * (1 - t / 100) / 100)
                se_o = sqrt(mine / 100 * (1 - mine / 100) / 100)
            tol = 4 * sqrt(se_t ** 2 + se_o ** 2) + 0.005
            bar = (mine <= 10) if arm < 2 else (mine >= 80)
            ok = abs(mine - t) / 100 <= tol and bar
            blind.append([f'T850 gate {nm} {aname}', 'calls/100', mine, t, f'tol {tol*100:.2f} calls; bar {"<=10" if arm<2 else ">=80"}',
                          'pass' if ok else 'fail', ref('t850', f'| {nm} |')])
    blind.append(['T850 structure', 'no adjacent retained lines', int(adj_ok), 1, 'exact', 'pass' if adj_ok else 'fail', 'results/t850/plan.md:0'])
    # anchors
    for nm in ('ZL3b', 'IT2a'):
        r, cl = results[(chosen[nm], nm)]
        a = T841[nm]
        src = ref('t841', f'| {nm} | Pooled')
        for k, (key, mine, tgt) in enumerate(zip(['paragraphs', 'pairs', 'S', 'E', 'reduction%'], r['t841'], a[:5])):
            exact(f'T841 {nm} pooled', key, mine, tgt, src)
        exact(f'T841 {nm} pooled', 'short omitted', r['short'], a[5], 'results/t841/README.md:0')
        exact(f'T841 {nm} pooled', 'empty omitted', r['empty'], a[6], 'results/t841/README.md:0')
        src = ref('t849', f'| {nm} | Clear')
        t49 = r.get('t849', ())
        for key, mine, tgt in zip(['pages', 'paragraphs', 'pairs', 'S', 'E', 'reduction%'], t49 or [None] * 6, T849[nm]):
            exact(f'T849 {nm} clear', key, mine, tgt, src)
    with open(os.path.join(OUT, 'blind.csv'), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['row', 'quantity', 'mine', 'target', 'tolerance', 'result', 'source'])
        w.writerows(blind)
    with open(os.path.join(OUT, 'checks.csv'), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['check', 'quantity', 'result', 'failing_case_file_line'])
        for b in blind:
            w.writerow([b[0], b[1], b[5], b[6] if b[5] == 'fail' else ''])
    print(open(os.path.join(OUT, 'loader.txt')).read())
    for r_ in score_rows:
        print(r_)
    for r_ in gate_rows:
        print(r_)
    print('fails', sum(1 for b in blind if b[5] == 'fail'), 'of', len(blind))

main()
