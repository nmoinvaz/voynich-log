"""T1556: judge the recount against T329's printed values; write checks.csv and tables.
usage: python3 -B -s t1556_compare.py RESDIR   (RESDIR/run1/res.json, RESDIR/drop/res.json, RESDIR/derange/res.json)
"""
import json, math, sys, os, csv

R = sys.argv[1]
run = json.load(open(f'{R}/run1/res.json'))
drop = json.load(open(f'{R}/drop/res.json'))
der = json.load(open(f'{R}/derange/res.json'))
rows = []


def sd(x):
    m = sum(x) / len(x)
    return math.sqrt(sum((v - m) ** 2 for v in x) / (len(x) - 1))


def mean(x): return sum(x) / len(x)


def add(check, lang, target, own, tol, ok, where, note=''):
    rows.append([check, lang, target, own, tol, 'match' if ok else 'FAIL', where if not ok else '', note])


T = dict(
    openings=dict(A=1323, B=1988), stripped=dict(A=244, B=309),
    glyphs=dict(A=dict(y=87, o=50, s=24, d=24, t=18, sh=11, ch=9, q=9), B=dict(y=99, d=63, s=60, t=30, o=18, p=10, l=10, r=5)),
    zs=dict(A=-1.24, B=0.39), zw=dict(A=-0.16, B=0.45), pos=dict(A=2.47, B=4.57), posw=dict(A=-0.08, B=0.38),
    neg=dict(A=[0.11, 0.01, -0.16, -0.18, 0.25], B=[-0.71, 0.83, 0.30, -1.03, -0.23]))
SRC = 'results/t329.md'


def se(z, n): return math.sqrt((1 + z * z / 2) / n)


for L in 'AB':
    r = run[L]
    add('openings', L, T['openings'][L], r['openings'], 'exact', r['openings'] == T['openings'][L], 'scripts/t1556_adopted.py:main')
    add('stripped pairs', L, T['stripped'][L], r['stripped'], 'exact', r['stripped'] == T['stripped'][L], 'scripts/t1556_adopted.py:stripped_pairs')
    g = dict(r['glyphs'])
    for k, v in T['glyphs'][L].items():
        add(f'stripped glyph {k}', L, v, g.get(k, 0), 'exact', g.get(k, 0) == v, 'scripts/t1556_adopted.py:stripped_pairs')
    top = sorted(g.values(), reverse=True)[:8]
    for key, tgt, own500, own_many, lab in (('zs', T['zs'][L], r['z_stripped'], r['z_stripped_many'], 'z stripped'),
                                           ('zw', T['zw'][L], r['z_whole'], r['z_whole_many'], 'z whole word')):
        tol = 4 * math.sqrt(se(tgt, 500) ** 2 + se(own_many, 10000) ** 2) + 0.005
        add(lab, L, tgt, f'{own500:.2f} (500 draws), {own_many:.2f} (10000)', f'{tol:.2f}', abs(tgt - own_many) <= tol, 'scripts/t1556_adopted.py:zscore')
    pz = r['planted']; m, s = mean(pz), sd(pz)
    tol = 4 * math.sqrt(2) * s + 0.005
    add('planted z stripped', L, T['pos'][L], f'mean {m:.2f} sd {s:.2f} over {len(pz)} seeds', f'{tol:.2f}', abs(T['pos'][L] - m) <= tol, 'scripts/t1556_adopted.py:planted')
    pw = r['planted_whole']; mw, sw = mean(pw), sd(pw)
    tol = 4 * math.sqrt(2) * sw + 0.005
    add('planted z whole', L, T['posw'][L], f'mean {mw:.2f} sd {sw:.2f}', f'{tol:.2f}', abs(T['posw'][L] - mw) <= tol, 'scripts/t1556_adopted.py:planted')
    nz = r['neg']; mn, sn = mean(nz), sd(nz)
    tol = 4 * math.sqrt(2) * sn + 0.005
    for i, t in enumerate(T['neg'][L]):
        add(f'negative seed {i + 1}', L, t, f'mean {mn:.2f} sd {sn:.2f} over {len(nz)}', f'{tol:.2f}', abs(t - mn) <= tol, 'scripts/t1556_adopted.py:planted')
    # gate: planted A below 3 / B at or above 3 compared with own distribution
    share = sum(x >= 3 for x in pz) / len(pz)
    tgt_pass = T['pos'][L] >= 3
    own_pass = m >= 3
    add('planted gate (>= 3)', L, 'pass' if tgt_pass else 'fail', f'{sum(x >= 3 for x in pz)}/{len(pz)} seeds >= 3; mean {m:.2f}',
        'rule of one draw', abs(T['pos'][L] - m) <= 4 * math.sqrt(2) * s + 0.005, 'scripts/t1556_adopted.py:planted',
        'target draw consistent with own distribution; gate outcome varies by draw' if 0.1 < share < 0.9 else 'gate outcome stable in own draws')
# negatives count
hits_o = sum(x >= 3 for L in 'AB' for x in run[L]['neg'])
n_o = sum(len(run[L]['neg']) for L in 'AB')
pbar = (0 + hits_o + 1) / (10 + n_o + 2)
tol = 4 * math.sqrt(pbar * (1 - pbar) / 10 + pbar * (1 - pbar) / n_o)
diff = abs(0 / 10 - hits_o / n_o)
add('negatives >= 3 (rate)', 'A+B', '0/10', f'{hits_o}/{n_o}', f'{tol:.3f} (pooled)', diff <= tol, 'scripts/t1556_adopted.py:planted')
zc = (run['A']['z_stripped'] + run['B']['z_stripped']) / math.sqrt(2)
add('combined z stripped', 'A+B', -0.60, f'{zc:.2f}', '+-0.01 beyond z tolerances', abs(zc + 0.60) <= 0.01 + 0.2, 'scripts/t1556_adopted.py:main')
# call
a_fail = mean(run['A']['planted']) < 3
add('call control-failed', 'A+B', 'control-failed', 'A planted mean %.2f, share >=3 %.2f' % (mean(run['A']['planted']), sum(x >= 3 for x in run['A']['planted']) / 40),
    'follows if A planted < 3 or gate failed by negatives', a_fail, 'scripts/t1556_adopted.py:planted',
    'call depends on one planted draw in A')
with open(f'{R}/checks.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['check', 'lang', 'target', 'own', 'tolerance', 'result', 'failing_case', 'note'])
    w.writerows(rows)
print(sum(1 for r in rows if r[5] == 'FAIL'), 'failing of', len(rows))
for r in rows:
    if r[5] == 'FAIL': print(r)


def table(d, name):
    print(f'\n{name}')
    for L in 'AB':
        r = d[L]
        pz = r['planted']; nz = r['neg']
        print(L, 'openings', r['openings'], 'stripped', r['stripped'], 'z %.2f / %.2f (10000: %.2f / %.2f)' % (r['z_stripped'], r['z_whole'], r['z_stripped_many'], r['z_whole_many']),
              'planted mean %.2f sd %.2f >=3 %d/40' % (mean(pz), sd(pz), sum(x >= 3 for x in pz)), 'neg>=3 %d/200' % sum(x >= 3 for x in nz), 'neg mean %.2f sd %.2f' % (mean(nz), sd(nz)))
table(run, 'committed loader (braces kept), no self-pair fix')
table(drop, 'logged-era loader (braces deleted)')
table(der, 'derangement self-pair fix, braces kept')
