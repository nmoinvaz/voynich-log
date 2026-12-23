"""T1332 controls C1 (T658 opener list), C2 (T358 n), C3 (fixtures, null mean). Writes controls.csv.
usage: t1332_controls.py DATA_DIR T658_PLAN T358_ZL T358_IT RECOUNT_ZL_JSON OUT_CSV"""
import csv
import itertools
import json
import math
import os
import re
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1332_lib as L  # noqa: E402

data, p658, t358z, t358i, jz, out = sys.argv[1:7]
rows = []


def add(cid, what, convention, target, own, ok):
    rows.append(dict(control=cid, what=what, convention=convention, target=target, own=own, ok='yes' if ok else 'NO'))


tgt = {}
for l in open(p658):
    if re.match(r'^\| \w+ \| \w+ \| [\d.]+ \|', l):
        a, b, e = [x.strip() for x in l.strip().strip('|').split('|')]
        tgt[(a, b)] = float(e)


def opener_stats(pages, mode):
    o, e = L.opener_tables(pages, mode, True, 'orig')
    E, O = defaultdict(float), Counter()
    for p in o:
        O.update(o[p])
        for k, v in e[p].items():
            E[k] += v
    return O, E


zl = os.path.join(data, 'ivtff', 'ZL3b-n.txt')
for conv, pages in (('first pass (plan reading)', L.parse(zl)), ('reviewed convention', L.build_paras(L.parse_code(zl)))):
    mode = 'a' if conv.startswith('first') else 'c'
    O, E = opener_stats(pages, mode)
    err = max(abs(E[k] - v) for k, v in tgt.items())
    add('C1', 'max |expected - T658 printed| over 89 pairs, ZL', conv, '<= 5e-6', '%.6f' % err, err <= 5e-6)
    add('C1', 'observed q>ch', conv, 63, O[('q', 'ch')], O[('q', 'ch')] == 63)
    add('C1', 'observed ch>q', conv, 23, O[('ch', 'q')], O[('ch', 'q')] == 23)


def t358n(path):
    m = re.search(r'\| Voynich A\+B \| (\d+) \|', open(path).read())
    a = re.search(r'\| Voynich A \| (\d+) \|', open(path).read())
    b = re.search(r'\| Voynich B \| (\d+) \|', open(path).read())
    return int(m[1]), int(a[1]), int(b[1])


for rd, path in (('ZL3b-n', t358z), ('IT2a-n', t358i)):
    f = os.path.join(data, 'ivtff', rd + '.txt')
    t = t358n(path)
    for conv, vp in (('first pass (plan reading)', L.vertical_pairs(L.parse(f), 'any')),
                     ('reviewed convention', L.vertical_code(L.parse_code(f)))):
        c = Counter(p[1] for p in vp)
        own = (len(vp), c['A'], c['B'])
        add('C2', 'vertical pairs A+B, A, B at d = 0, ' + rd, conv, '%d, %d, %d' % t, '%d, %d, %d' % own, own == t)

# C3 fixtures
lines = []
for cs in ('q', 'o', 'q', 'o', 'd', 'y'):
    ln = L.Line()
    ln.kept = [(cs, 0, 1, 0)]
    ln.words = [cs]
    ln.gap = False
    lines.append(ln)
pg = [dict(name='p', lang='A', paras=[lines])]
o, e = L.opener_tables(pg, 'c', True, 'orig')
mid = [lines[2].kept[0][0], lines[3].kept[0][0]]
cs = [ln.kept[0][0] for ln in lines]
acc = defaultdict(float)
orders = list(itertools.permutations(cs[2:5]))
for od in orders:
    seq = cs[:2] + list(od) + cs[5:]
    for a, b in zip(seq, seq[1:]):
        acc[(a, b)] += 1 / len(orders)
dif = max(abs(acc[k] - e['p'].get(k, 0)) for k in set(acc) | set(e['p']))
add('C3', 'opener expectation vs enumeration of middle orders (6 lines, 3 middle)', 'fixture', '<= 1e-9', '%.2e' % dif, dif <= 1e-9)
mi2 = L.mi({('a', 'a'): 5, ('b', 'b'): 5})
add('C3', 'MI of a perfect 2 x 2 table (nats)', 'fixture', '%.6f' % math.log(2), '%.6f' % mi2, abs(mi2 - math.log(2)) < 1e-12)
mi0 = L.mi({('a', 'a'): 4, ('a', 'b'): 4, ('b', 'a'): 4, ('b', 'b'): 4})
add('C3', 'MI of an independent 2 x 2 table', 'fixture', 0, '%.2e' % mi0, abs(mi0) < 1e-12)
sp = L.spearman([1, 2, 3, 4, 5], [2, 1, 4, 3, 5])
add('C3', 'Spearman rho of 5 points, 1 - 6 sum d^2/120', 'fixture', 0.8, '%.4f' % sp, abs(sp - 0.8) < 1e-12)
sp2 = L.spearman([1, 2, 2, 4], [1, 2, 3, 4])
sp2ref = 0.948683298
add('C3', 'Spearman rho with a tie (average ranks)', 'fixture', sp2ref, '%.6f' % sp2, abs(sp2 - sp2ref) < 1e-6)
R = json.load(open(jz))
mc, sd, ex = R['mc']['mean_cell'], R['mc']['sd_cell'], R['tables']['AB']['me']
n = R['mc']['draws']
worst = max(abs(mc.get(k, 0) - ex[k]) / (sd.get(k, 0) / math.sqrt(n) or 1) for k in ex if sd.get(k, 0) > 0)
add('C3', 'worst |MC mean - exact mean| in SE over all 144 cells, ZL (10000 draws)', 'reviewed convention', '<= 4.5', '%.2f' % worst, worst <= 4.5)
with open(out, 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
