"""Judge the recount against the values T1640 logged.

usage: t1662_compare.py <recount json> <output csv>
"""
import csv
import json
import math
import sys

PAIRS = ('ch/sh', 'o/qo', 't/k')
R = json.load(open(sys.argv[1]))
rows = []


def row(name, deciding, target, mine, tol, ok):
    rows.append((name, 'yes' if deciding else 'no', target, mine, tol, 'pass' if ok else 'fail'))


def exact(name, deciding, target, mine, digits=None):
    if digits is not None:
        mine = f'{mine:.{digits}f}'
        target = f'{target:.{digits}f}'
    row(name, deciding, target, mine, 'exact', str(target) == str(mine))


def near(name, deciding, target, mine, tol, digits=4):
    row(name, deciding, f'{target:.{digits}f}', f'{mine:.{digits}f}', f'{tol:.{digits}f}',
        abs(target - mine) <= tol)


def share(name, deciding, t, o, n, digits, scale=1, floor=None):
    """t and o are shares; scale turns them back into the printed unit."""
    half = 0.5 * 10 ** -digits
    edge = lambda x: x <= 0 or x >= 1 or (floor is not None and x <= floor)
    if edge(t) or edge(o):
        pbar = (t * n + o * n + 1) / (2 * n + 2)
        se = math.sqrt(2 * pbar * (1 - pbar) / n)
    else:
        se = math.sqrt((t * (1 - t) + o * (1 - o)) / n)
    near(name, deciding, t * scale, o * scale, 4 * se * scale + half, digits)


def quant(name, deciding, t, o, sd):
    near(name, deciding, t, o, 4 * math.sqrt(2) * sd + 0.00005)


G, I = R['GC2a'], R['IT2a']
exact('GC2a pages', True, 186, G['pages'])
exact('GC2a lines left', True, 3202, G['lines'])
exact('GC2a opening lines dropped', True, 742, G['dropped'])
exact('GC2a @ lines without <%>', False, 9, G['at_without_start'])
exact('IT2a @ lines without <%>', False, 2, I['at_without_start'])
for k, n in zip(PAIRS, (19, 23, 25)):
    exact(f'GC2a all-page twin pairs {k} (T1607 lists)', False, n, G['twins_all_pages'][k])

CONTROL = {'GC2a': [(11, .0469, .0287, 19, 0), (20, .0468, .0242, 20, 0), (20, .0482, .0272, 20, 0)],
           'IT2a': [(12, .0555, .0290, 20, 0), (21, .0491, .0238, 20, 0), (19, .0517, .0279, 19, 1)]}
for f, targets in CONTROL.items():
    d = f == 'GC2a'
    for k, (n, D, q, planted, unplanted) in zip(PAIRS, targets):
        c = R[f]['control'][k]
        exact(f'{f} {k} control twin pairs', d, n, len(R[f]['pair_list'][k]))
        quant(f'{f} {k} mean planted D', d, D, c['planted_D'], c['sd_D'] / math.sqrt(20))
        quant(f'{f} {k} mean q99 of copies', d, q, c['q99'], c['sd_q99'] / math.sqrt(20))
        share(f'{f} {k} planted passes of 20', d, planted / 20, c['planted'] / 20, 20, 0, 20)
        share(f'{f} {k} unplanted passes of 20', d, unplanted / 20, c['unplanted'] / 20, 20, 0, 20)
        exact(f'{f} {k} gate', d, 'passes', c['gate'])

MAIN = [(.4847, .4603, .0244, .0201, .0285, .026, 7, 11, 'beyond q95 only'),
        (.4767, .4519, .0247, .0178, .0245, .011, 13, 20, 'passes'),
        (.4230, .4640, -.0410, -.0221, -.0294, .001, 13, 20, 'passes')]
for k, (A, B, D, q95, q99, p, tw, n, res) in zip(PAIRS, MAIN):
    m, sw = G['main'][k], G['main'][k]['sweep']
    name = f'GC2a {k}'
    exact(f'{name} A', True, A, m['A'], 4)
    exact(f'{name} B', True, B, m['B'], 4)
    exact(f'{name} D', True, D, m['D'], 4)
    quant(f'{name} q95', True, q95, m['q95'], sw['sd_q95'])
    quant(f'{name} q99', True, q99, m['q99'], sw['sd_q99'])
    share(f'{name} p', True, p, m['p'], 1000, 3, floor=1 / 1001)
    exact(f'{name} twins in direction', True, f'{tw}/{n}', f"{m['twins']}/{m['pairs']}")
    exact(f'{name} result', True, res, m['result'])
exact('GC2a call', True, 'supported', G['call'])

o = G['main']['o/qo']
share('GC2a o/qo null values at least D', False, 10 / 1000, o['hits'] / 1000, 1000, 0, 1000)
for label, m, D, passes, p in (('<%> or @', o, .0247, 63, .0094),
                               ('<%> only', G['readings']['only_start']['main']['o/qo'], .0246, 61, .0095)):
    exact(f'o/qo {label} D', False, D, m['D'], 4)
    share(f'o/qo {label} nulls passed of 100', False, passes / 100, m['sweep']['pass99'] / 100, 100, 0, 100)
    near(f'o/qo {label} p over 100000 orders', False, p, m['sweep']['p_long'],
         4 * math.sqrt(2 * p * (1 - p) / 100000) + 0.00005)

KEPT = [(.0342, .0232, .0411, .0243), (.0193, .0196, .0212, .0218), (-.0431, -.0229, -.0420, -.0258)]
for k, (d1, q1, d2, q2) in zip(PAIRS, KEPT):
    sd = G['main'][k]['sweep']['sd_q99']
    exact(f'kept own list {k} D', False, d1, G['kept_own'][k]['D'], 4)
    quant(f'kept own list {k} q99', False, q1, G['kept_own'][k]['q99'], sd)
    exact(f'kept deciding list {k} D', False, d2, G['kept_same'][k]['D'], 4)
    quant(f'kept deciding list {k} q99', False, q2, G['kept_same'][k]['q99'], sd)

for label, key, ds, beyond, read in (
        ('only <%>', 'only_start', (.0244, .0246, -.0408), 1, 'mixed'),
        ('page top and after <$>', 'top', (.0243, .0250, -.0413), 2, 'supported'),
        ('8 lines after removal', 'after8', (.0232, .0275, -.0391), 2, 'supported'),
        ('! words kept', 'bang', (.0236, .0247, -.0409), 2, 'supported')):
    x = G['readings'][key]
    for k, d in zip(PAIRS, ds):
        exact(f'{label} {k} D', False, d, x['main'][k]['D'], 4)
    exact(f'{label} ch/sh result', False, 'beyond q95 only', x['main']['ch/sh']['result'])
    exact(f'{label} pairs beyond q99', False, beyond, sum(x['main'][k]['result'] == 'passes' for k in PAIRS))
    exact(f'{label} would read', False, read, x['call'])
exact('8 lines after removal pages', False, 171, G['readings']['after8']['pages'])

ITV = [(.0181, .0209, .0295, 'short of q95', .0344), (.0164, .0179, .0241, 'short of q95', .0159),
       (-.0446, -.0203, -.0282, 'passes', -.0405)]
for k, (D, q95, q99, res, kept) in zip(PAIRS, ITV):
    m, sw = I['main'][k], I['main'][k]['sweep']
    exact(f'IT2a {k} D', False, D, m['D'], 4)
    quant(f'IT2a {k} q95', False, q95, m['q95'], sw['sd_q95'])
    quant(f'IT2a {k} q99', False, q99, m['q99'], sw['sd_q99'])
    exact(f'IT2a {k} result', False, res, m['result'])
    exact(f'IT2a {k} D kept own list', False, kept, I['kept_own'][k]['D'], 4)
exact('IT2a call', False, 'mixed', I['call'])

for i, (a, b) in enumerate(zip((.153, .089, .102, .107, .057), (.023, .029, .029, .029, .027))):
    exact(f'p/f share fifth {i + 1} first lines kept', False, a, G['shares_kept'][i], 3)
    exact(f'p/f share fifth {i + 1} first lines dropped', False, b, G['shares_dropped'][i], 3)
exact('p/f share opening lines', False, .322, G['shares_open_other'][0], 3)
exact('p/f share other lines', False, .027, G['shares_open_other'][1], 3)

with open(sys.argv[2], 'w', newline='') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(('value', 'deciding', 't1640', 'recount', 'tolerance', 'outcome'))
    w.writerows(rows)
fails = [r for r in rows if r[5] == 'fail']
print(len(rows), 'rows,', len(fails), 'fail,', sum(r[1] == 'yes' for r in fails), 'deciding')
for r in fails:
    print(r)
