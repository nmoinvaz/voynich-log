"""T1710: compare a t1710_recount.py output with T693's committed tables, under plan.md tolerances.

usage: python3 -I -B scripts/t1710_judge.py RUN.md OUT.csv
Reads only results/t693 tables (README.md, plan.md, tables.md). Run from the worktree root.
"""
import csv
import math
import sys

TOL_END = 4 * math.sqrt(2) * 0.0598


def tables(path):
    out = []
    cur = None
    for i, l in enumerate(open(path, encoding='utf-8'), 1):
        l = l.rstrip('\n')
        if l.startswith('|'):
            cells = [c.strip() for c in l.strip().strip('|').split('|')]
            if cur is None:
                cur = {'hdr': cells, 'rows': [], 'line': i}
                out.append(cur)
            elif set(''.join(cells)) <= set('-: '):
                pass
            else:
                cur['rows'].append((i, cells))
        else:
            cur = None
    return out


def num(s):
    return float(s.replace('−', '-').replace('+', ''))


def find(tabs, first, second=None):
    r = [t for t in tabs if t['hdr'][0] == first and (second is None or t['hdr'][1] == second)]
    return r


def keyed(t, kcols):
    d = {}
    for i, c in t['rows']:
        d[tuple(c[:kcols])] = (i, dict(zip(t['hdr'], c)))
    return d


run = tables(sys.argv[1])
rundata = {}
for t in run:
    rundata.setdefault(t['hdr'][0] + '|' + t['hdr'][1] + '|' + t['hdr'][2], t)

readme = tables('results/t693/README.md')
plan = tables('results/t693/plan.md')
tabl = tables('results/t693/tables.md')

rows = []
DECIDING_ZLB = {('ZL3b-B', '2'), ('ZL3b-B', '3')}
HYP = {('ZL3b-A', '1'), ('IT2a-B', '2'), ('IT2a-B', '3'), ('GC2a-B', '2'), ('GC2a-B', '3')}


def deciding(key, q):
    if key in DECIDING_ZLB:
        return 'yes'
    if key in HYP and q in ('Mean', 'Lines'):
        return 'yes'
    if key == ('ZL3b-A', '1') and q in ('Low', 'High'):
        return 'yes'
    return 'no'


def add(ref, key, q, mine, tgt, tol, dec=None, fmt='%.6f'):
    ok = abs(mine - tgt) <= tol
    rows.append([ref, '%s %s' % key if isinstance(key, tuple) else key, q,
                 deciding(key, q) if dec is None else dec, fmt % mine, fmt % tgt, '%.7g' % tol, 'pass' if ok else 'fail'])


def myrow(title, key):
    for t in run:
        if t['hdr'][:3] == title:
            for i, c in t['rows']:
                if (c[0], c[1]) == key:
                    return dict(zip(t['hdr'], c))
    return None


def myrows(title):
    for t in run:
        if t['hdr'][:3] == title:
            return {(c[0], c[1]): dict(zip(t['hdr'], c)) for i, c in t['rows']}
    return {}


def tb(first, col):
    return [t for t in run if t['hdr'][0] == first and col in t['hdr']]


def rd(t):
    return {(c[0], c[1] if t['hdr'][1] == 'Hand' else '-'): dict(zip(t['hdr'], c)) for i, c in t['rows']}


runtxt = open(sys.argv[1], encoding='utf-8').read()
cont_run = rd(tb('Reading', 'Main-gate')[0])
para_run = rd(tb('Reading', 'Main-gate')[1])
cal_run = rd(tb('Reading', 'Mean-in-SE')[0])
rec_run = rd(tb('Reading', 'Detections')[0])
inv_run = rd(tb('Reading', 'Main-assigned')[0])
t667_run = rd(tb('Text', 'Physical')[0])

cont = [t for t in readme if t['hdr'][0] == 'Reading' and 'Main-gate' in t['hdr']][0]
for i, c in cont['rows']:
    d = dict(zip(cont['hdr'], c))
    key = (d['Reading'], d['Hand'])
    m = cont_run[key]
    ref = 'results/t693/README.md:%d' % i
    s = (num(d['High']) - num(d['Low'])) / 3.92
    add(ref, key, 'Pages', num(m['Pages']), num(d['Pages']), 0, fmt='%d')
    add(ref, key, 'Lines', num(m['Lines']), num(d['Lines']), 0, fmt='%d')
    add(ref, key, 'Null-SD', num(m['Null-SD']), num(d['Null-SD']), 5e-8, fmt='%.7f')
    add(ref, key, 'Mean', num(m['Mean']), num(d['Mean']), 5e-7)
    add(ref, key, 'Mean/null-SD', num(m['Mean/null-SD']), num(d['Mean/null-SD']), 5e-5, fmt='%.4f')
    add(ref, key, 'Low', num(m['Low']), num(d['Low']), TOL_END * s + 5e-7)
    add(ref, key, 'High', num(m['High']), num(d['High']), TOL_END * s + 5e-7)
    rows.append([ref, '%s %s' % key, 'Main-gate', 'yes' if key in DECIDING_ZLB else 'no', m['Main-gate'], d['Main-gate'], 'equal',
                 'pass' if m['Main-gate'] == d['Main-gate'] else 'fail'])

cal = [t for t in plan if 'Mean-in-SE' in t['hdr']][0]
for i, c in cal['rows']:
    d = dict(zip(cal['hdr'], c))
    key = (d['Reading'], d['Hand'])
    m = cal_run[key]
    ref = 'results/t693/plan.md:%d' % i
    add(ref, key, 'Cal Pages', num(m['Pages']), num(d['Pages']), 0, dec='no', fmt='%d')
    add(ref, key, 'Cal Lines', num(m['Lines']), num(d['Lines']), 0, dec='no', fmt='%d')
    add(ref, key, 'Cal Final', num(m['Final']), num(d['Final']), 0, dec='no', fmt='%d')
    add(ref, key, 'Word-SD', num(m['Word-SD']), num(d['Word-SD']), 5e-6, dec='no', fmt='%.5f')
    add(ref, key, 'Cal Null-SD', num(m['Null-SD']), num(d['Null-SD']), 5e-8, dec='no', fmt='%.7f')
    add(ref, key, 'Shuffle mean', num(m['Mean']), num(d['Mean']), 4 * math.sqrt(2 / 200) + 5e-7, dec='no')
    add(ref, key, 'Shuffle variance', num(m['Variance']), num(d['Variance']), 4 * math.sqrt(2) * math.sqrt(2 / 200) + 5e-7, dec='no')
    add(ref, key, 'Mean-in-SE', num(m['Mean-in-SE']), num(d['Mean-in-SE']), 4 * math.sqrt(2) + 5e-6, dec='no', fmt='%.5f')

import re
pl = [(i, l) for i, l in enumerate(open('results/t693/plan.md', encoding='utf-8'), 1) if l.startswith('2400 draws')][0]
tm = re.findall(r'[-+]?\d+\.\d+', pl[1])
mm = re.search(r'2400 draws\. Mean ([-+]\d+\.\d+), variance (\d+\.\d+), maximum absolute text mean in SE (\d+\.\d+)', runtxt)
r0 = 'results/t693/plan.md:%d' % pl[0]
add(r0, 'pooled', 'Pooled mean', float(mm.group(1)), float(tm[0]), 4 * math.sqrt(2 / 2400) + 5e-7, dec='yes')
add(r0, 'pooled', 'Pooled variance', float(mm.group(2)), float(tm[1]), 4 * math.sqrt(2) * math.sqrt(2 / 2400) + 5e-7, dec='yes')
add(r0, 'pooled', 'Max text mean in SE', float(mm.group(3)), float(tm[2]), 4 * math.sqrt(2) + 5e-6, dec='yes', fmt='%.5f')

rec = [t for t in plan if 'Detections' in t['hdr']][0]
for i, c in rec['rows']:
    d = dict(zip(rec['hdr'], c))
    key = (d['Reading'], d['Hand'])
    m = rec_run[key]
    ref = 'results/t693/plan.md:%d' % i
    for q in ('Detections', 'Unplanted-negative'):
        a, b = num(m[q]), num(d[q])
        pb = (a + b + 1) / 42
        tol = 4 * math.sqrt(40 * pb * (1 - pb)) + 0.5
        add(ref, key, q, a, b, tol, dec=('yes' if q == 'Detections' and key in DECIDING_ZLB else 'no'), fmt='%d')
    sc = [x for x in cont['rows'] if (x[1][0], x[1][1]) == key][0][1]
    sw = (num(sc[cont['hdr'].index('High')]) - num(sc[cont['hdr'].index('Low')])) / 3.92
    add(ref, key, 'Min-upper', num(m['Min-upper']), num(d['Min-upper']), TOL_END * sw + 5e-7, dec='no')
    add(ref, key, 'Max-upper', num(m['Max-upper']), num(d['Max-upper']), TOL_END * sw + 5e-7, dec='no')
    rows.append([ref, '%s %s' % key, 'Status', 'yes' if key in DECIDING_ZLB else 'no', m['Status'], d['Status'], 'equal',
                 'pass' if m['Status'] == d['Status'] else 'fail'])

inv = [t for t in plan if 'Main-assigned' in t['hdr']][0]
for i, c in inv['rows']:
    d = dict(zip(inv['hdr'], c))
    m = inv_run[(d['Reading'], '-')]
    ref = 'results/t693/plan.md:%d' % i
    for q in ('Main', 'Final', 'Main-assigned', 'Final-assigned', 'Main-omitted', 'Final-omitted'):
        add(ref, (d['Reading'], '-'), 'Inv ' + q, num(m[q]), num(d[q]), 0, dec='no', fmt='%d')

t667 = tables('results/t667/tables.md')
inv7 = [t for t in t667 if t['hdr'][:2] == ['Text', 'Physical']][0]
for i, c in inv7['rows']:
    d = dict(zip(inv7['hdr'], c))
    if (d['Text'], '-') not in t667_run:
        continue
    m = t667_run[(d['Text'], '-')]
    for q in inv7['hdr'][1:]:
        add('results/t667/tables.md:%d' % i, (d['Text'], '-'), 'T667 ' + q, num(m[q]), num(d[q]), 0, dec='no', fmt='%d')

pe = [t for t in tabl if 'Main-gate' in t['hdr']][1]
for i, c in pe['rows']:
    d = dict(zip(pe['hdr'], c))
    key = (d['Reading'], d['Hand'])
    m = para_run[key]
    ref = 'results/t693/tables.md:%d' % i
    s = (num(d['High']) - num(d['Low'])) / 3.92
    add(ref, key, 'Para pages', num(m['Pages']), num(d['Pages']), 0, dec='no', fmt='%d')
    add(ref, key, 'Para lines', num(m['Lines']), num(d['Lines']), 0, dec='no', fmt='%d')
    add(ref, key, 'Para mean', num(m['Mean']), num(d['Mean']), 5e-7, dec='no')
    add(ref, key, 'Para null-SD', num(m['Null-SD']), num(d['Null-SD']), 5e-8, dec='no', fmt='%.7f')
    add(ref, key, 'Para low', num(m['Low']), num(d['Low']), TOL_END * s + 5e-7, dec='no')
    add(ref, key, 'Para high', num(m['High']), num(d['High']), TOL_END * s + 5e-7, dec='no')

dm = re.search(r'Decision for ZL B: (.*?) \(', runtxt)
rows.append(['results/t693/README.md:7', 'ZL3b-B', 'Decision', 'yes', dm.group(1), 'shared', 'equal',
             'pass' if dm.group(1) == 'shared' else 'fail'])

w = csv.writer(open(sys.argv[2], 'w', newline='', encoding='utf-8'), lineterminator='\n')
w.writerow(['ref', 'sample', 'quantity', 'deciding', 'mine', 'target', 'tolerance', 'result'])
w.writerows(rows)
nd = [r for r in rows if r[3] == 'yes']
print('rows %d, fail %d; deciding %d, deciding fail %d' % (
    len(rows), sum(r[7] == 'fail' for r in rows), len(nd), sum(r[7] == 'fail' for r in nd)))
