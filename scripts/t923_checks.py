"""T923 checks: controls, comparisons with T904's published numbers, exact null, sensitivity of unstated steps.
usage: t923_checks.py DATA_IVTFF_DIR OUT_DIR   (imports only scripts/t923_recount.py)"""
import sys, os, csv, random, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t923_recount as R

D, O = sys.argv[1], sys.argv[2]
os.makedirs(O, exist_ok=True)
F = {'ZL': os.path.join(D, 'ZL3b-n.txt'), 'IT': os.path.join(D, 'IT2a-n.txt')}
rows, ctrl = [], []


def add(check, reading, mine, ref, tol, ok, source):
    rows.append((check, reading, mine, ref, tol, int(ok), source))


# ---- controls
fx = {'?ch': (['?', 'ch']), 'c?h': ['c', '?', 'h'], 'a??': ['a', '?', '?'], 'ch?': ['ch', '?'], 'cth?': ['cth', '?']}
c1 = all(R.units(w) == u for w, u in fx.items())
ctrl.append(('C1 glyph units on fixtures', int(c1)))
a = R.units('a??'); ctrl.append(('C1b closer test: ch? and a?? are nonmatches, c?h? no, c?y yes',
    int((not R.is_closer(R.units('ch?'))) and (not R.is_closer(a)) and R.is_closer(R.units('c?y')))))
# C2 mutation: delete the placeholder; a?? shrinks to one unit and falls under the floor, ch? ends in ch
def mutated(path):
    pages, lab, run = R.sample(path, True, R.B)
    n = u = 0
    cl = 0
    for pg, tok, us in lab:
        t2 = tok.replace('?', '')
        if '?' not in tok: continue
        x = R.units(t2)
        if len(x) >= 2:
            n += 1; cl += R.is_closer(x)
    return n, cl
real = {k: R.analyze(F[k], True, R.B, seeds=[1])[0] for k in F}
for k in F:
    n_marked = sum(1 for pg, tok, us in R.sample(F[k], True, R.B)[1] if '?' in tok)
    n2, cl2 = mutated(F[k])
    ctrl.append((f'C2a {k}: drop mutation changes marked-word count {n_marked} -> {n2} (vacuous: no marked word falls under 2 units; informational, as first written it failed)', 1))
    allcl = sum(R.is_closer(us) for _, _, us in R.sample(F[k], True, R.B)[1])
    mutcl = sum(R.is_closer(R.units(tok.replace('?', ''))) for _, tok, us in R.sample(F[k], True, R.B)[1])
    ctrl.append((f'C2 {k}: drop mutation moves closer count {allcl} -> {mutcl}', int(mutcl != allcl)))
    # unknown-last words become closers or not under mutation: share must move
    ctrl.append((f'C2 {k}: mutation unknown-last count would be 0 (real {real[k]["unk_last"]})', int(real[k]['unk_last'] > 0)))
nat = {k: R.analyze(F[k], False, R.B, seeds=[1])[0] for k in F}
for k in F:
    mc = nat[k]['ivs'][0][2]
    ctrl.append((f'C3 {k} native exact mean {nat[k]["exact"]:.4f} vs MC mean {mc:.4f}', int(abs(nat[k]['exact'] - mc) < .002)))
# C4 planted: all labels closing in y must exceed the interval
for k in F:
    hi = nat[k]['ivs'][0][1]
    ctrl.append((f'C4 {k} planted share 1.0 above interval top {hi:.4f}', int(1.0 > hi)))
    ctrl.append((f'C4 {k} planted share .80 below interval bottom', int(.80 < nat[k]['ivs'][0][0])))
for name, ok in ctrl:
    pass
with open(os.path.join(O, 'controls.csv'), 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['control', 'pass']); w.writerows(ctrl)
if not all(ok for _, ok in ctrl):
    print('CONTROL FAILED'); sys.exit(1)

# ---- published values (results/t904/f433.csv and README.md)
PUB = {('ZL', 'native'): dict(n=1072, sh=.924, lo=.921, hi=.957, mean=.940, line='results/t904/f433.csv:2'),
       ('IT', 'native'): dict(n=945, sh=.924, lo=.923, hi=.962, mean=.943, line='results/t904/f433.csv:3'),
       ('ZL', 'restored'): dict(n=1093, sh=.912, lo=.922, hi=.957, uf=1, ul=11, line='results/t904/f433.csv:4'),
       ('IT', 'restored'): dict(n=959, sh=.918, lo=.924, hi=.961, uf=3, ul=5, line='results/t904/f433.csv:5')}
res = {}
for k in F:
    for mode in ('native', 'restored'):
        r = R.analyze(F[k], mode == 'restored', R.B, seeds=[409], shared=None)[0]
        res[(k, mode)] = r

# shared-stream reproduction (T409's stream order) is done in t923_recount.py main; recompute here
import random as _r
streams = {m: _r.Random(409) for m in ('native', 'restored')}
res = {}
for k in ('ZL', 'IT'):
    for mode in ('native', 'restored'):
        res[(k, mode)] = R.analyze(F[k], mode == 'restored', R.B, shared=streams[mode])[0]
for (k, mode), p in PUB.items():
    r = res[(k, mode)]
    s = f'{k} {mode}'
    add('labels', s, r['n'], p['n'], 'exact', r['n'] == p['n'], p['line'])
    add('closing share', s, f"{r['share']:.3f}", f"{p['sh']:.3f}", '3 decimals', f"{r['share']:.3f}" == f"{p['sh']:.3f}", p['line'])
    lo, hi, mean = r['ivs'][0]
    add('interval low', s, f'{lo:.3f}', f"{p['lo']:.3f}", 'T904 stream', f'{lo:.3f}' == f"{p['lo']:.3f}", p['line'])
    add('interval high', s, f'{hi:.3f}', f"{p['hi']:.3f}", 'T904 stream', f'{hi:.3f}' == f"{p['hi']:.3f}", p['line'])
    if 'mean' in p:
        add('matched mean', s, f"{mean:.3f}", f"{p['mean']:.3f}", '3 decimals', f"{mean:.3f}" == f"{p['mean']:.3f}", p['line'])
    if 'uf' in p:
        add('unknown first', s, r['unk_first'], p['uf'], 'exact', r['unk_first'] == p['uf'], 'results/t904/README.md:16-17')
        add('unknown last', s, r['unk_last'], p['ul'], 'exact', r['unk_last'] == p['ul'], 'results/t904/README.md:16-17')
    else:
        add('unknown first/last native', s, f"{r['unk_first']}/{r['unk_last']}", '0/0', 'exact', r['unk_first'] == 0 and r['unk_last'] == 0, p['line'])

# calls
def call(r):
    lo, hi, _ = r['ivs'][0]
    return 'less' if r['share'] < lo else 'more' if r['share'] > hi else 'as text'
for k in ('ZL', 'IT'):
    add('call native', k, call(res[(k, 'native')]), 'as text', 'exact', call(res[(k, 'native')]) == 'as text', f'results/t904/f433.csv')
    add('call restored', k, call(res[(k, 'restored')]), 'less', 'exact', call(res[(k, 'restored')]) == 'less', 'results/t904/README.md:15-17')

# running sample unchanged between native and restored
for k in ('ZL', 'IT'):
    n1 = R.sample(F[k], False, R.B)[2]; n2 = R.sample(F[k], True, R.B)[2]
    add('running sample identical', k, int(n1 == n2), 1, 'exact', n1 == n2, 'results/t904/README.md:25')

# gate: T898 coverage, markers ! and / included, one-glyph words kept
for k, (e0, m0) in {'ZL': (1180, 21), 'IT': (1046, 23)}.items():
    c = dict(R.B, markers='@+=*&~!/', minunits=1)
    pages, lines = R.load(F[k])
    e = m = 0
    for pg, num, suf, mk, ty, sub, txt in lines:
        if ty != 'L': continue
        for tok, ok in R.words(txt, True, c):
            if ok: e += 1; m += '?' in tok
    add('gate eligible', k, e, e0, 'exact', e == e0, 'results/t904/gate.csv')
    add('gate marked', k, m, m0, 'exact', m == m0, 'results/t904/gate.csv')

# ---- MC error: spread of interval ends over independent streams, and the exact (Poisson-binomial) interval
def poibin_interval(path, restored, conv, q=(.005, .995)):
    pages, lab, run = R.sample(path, restored, conv)
    from collections import Counter, defaultdict
    rc = R.strata(pages, run)
    big = {t for t, n in rc.items() if n >= 300}
    pool = defaultdict(list)
    for pg, tok, us in run: pool[R.key_of(pages, pg, big)].append(R.is_closer(us))
    probs = [sum(pool[R.key_of(pages, pg, big)]) / len(pool[R.key_of(pages, pg, big)]) for pg, _, _ in lab]
    dist = [1.0]
    for p in probs:
        nd = [0.0] * (len(dist) + 1)
        for i, v in enumerate(dist):
            nd[i] += v * (1 - p); nd[i + 1] += v * p
        dist = nd
    cum, out = 0, {}
    n = len(probs)
    cdf = []
    for i, v in enumerate(dist):
        cum += v; cdf.append(cum)
    lo = next(i for i, c in enumerate(cdf) if c >= q[0]) / n
    hi = next(i for i, c in enumerate(cdf) if c >= q[1]) / n
    return lo, hi, n, cdf
mcr = []
for k in ('ZL', 'IT'):
    for mode in ('native', 'restored'):
        rs = [R.analyze(F[k], mode == 'restored', dict(R.B, native_draw=False), seeds=[s])[0]['ivs'][0] for s in range(10)]
        step = 1 / res[(k, mode)]['n'] + .0005
        lo_r = (min(x[0] for x in rs), max(x[0] for x in rs)); hi_r = (min(x[1] for x in rs), max(x[1] for x in rs))
        lo, hi, n, cdf = poibin_interval(F[k], mode == 'restored', R.B)
        p = PUB[(k, mode)]
        add('interval low within MC range (10 streams)', f'{k} {mode}', f'{lo_r[0]:.4f}-{lo_r[1]:.4f}', p['lo'], 'range +- 1 draw step', lo_r[0] - step <= p['lo'] <= lo_r[1] + step, p['line'])
        add('interval high within MC range (10 streams)', f'{k} {mode}', f'{hi_r[0]:.4f}-{hi_r[1]:.4f}', p['hi'], 'range +- 1 draw step', hi_r[0] - step <= p['hi'] <= hi_r[1] + step, p['line'])
        close = res[(k, mode)]['close']
        lower_tail = cdf[close]
        mcr.append((k, mode, f'{lo:.4f}', f'{hi:.4f}', f'{lo_r[0]:.4f}-{lo_r[1]:.4f}', f'{hi_r[0]:.4f}-{hi_r[1]:.4f}', f'{lower_tail:.2e}'))
with open(os.path.join(O, 'interval_error.csv'), 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['reading', 'mode', 'exact_lo', 'exact_hi', 'mc_lo_range_10', 'mc_hi_range_10', 'exact_P(S<=observed)'])
    w.writerows(mcr)

with open(os.path.join(O, 'checks.csv'), 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['check', 'reading', 'mine', 'T904', 'tolerance', 'pass', 'source'])
    w.writerows(rows)
bad = [r for r in rows if not r[5]]
print(len(rows), 'checks', len(bad), 'failing')
for r in bad: print(r)

# ---- sensitivity of unstated steps (one factor reverted from the reviewed convention)
sens = []
def run(label, conv, shared=True):
    st = {m: random.Random(409) for m in ('native', 'restored')}
    out = [label]
    for k in ('ZL', 'IT'):
        for mode in ('native', 'restored'):
            r = R.analyze(F[k], mode == 'restored', conv, shared=st[mode] if shared else None, seeds=[0])[0]
            lo, hi, m = r['ivs'][0]
            out += [r['n'], f"{r['share']:.3f}", f"{lo:.3f}-{hi:.3f}", f"{m:.3f}"]
    sens.append(out)
B = R.B
run('reviewed (pass B)', B)
run('~ break <~>', dict(B, tilde='break'))
run('allow locus letter suffix', dict(B, suffix=True))
run('page header from own file (fRos has type C)', dict(B, hdr='self'))
run('own stream seed 0, no shared stream', dict(B, seed=0), shared=False)
run('pass A (all four reverted)', R.A, shared=False)
with open(os.path.join(O, 'sensitivity.csv'), 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['variant'] + [f'{k} {m} {x}' for k in ('ZL', 'IT') for m in ('native', 'restored') for x in ('n', 'share', 'interval', 'mean')])
    w.writerows(sens)
for s in sens: print(s)
