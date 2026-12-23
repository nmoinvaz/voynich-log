"""Compare T829's stated numbers with the recount. Usage: t1277_checks.py DIR"""
import csv
import json
import math
import os
import sys

out = sys.argv[1]


def load(name):
    with open(os.path.join(out, name)) as f:
        return json.load(f)


score, gate = load('score.json'), load('gate.json')
rows = []


def add(name, theirs, mine, se, unit, deciding, source):
    tolerance = 3 * se + unit / 2
    rows.append([name, theirs, mine if isinstance(mine, int) else '%.4f' % mine, '%.4f' % tolerance,
                 'yes' if abs(theirs - mine) <= tolerance + 1e-12 else 'no', deciding, source])


def d(key, label, theirs, deciding, source):
    got = score[key][label]
    add('%s %s D' % (key, label), theirs, got['D'], got['se_D'], .001, deciding, source)


def p(key, label, theirs, unit, deciding, source):
    got = score[key][label]['p']
    add('%s %s p' % (key, label), theirs, got, math.sqrt(got * (1 - got) / 1000), unit, deciding, source)


F, R = 'findings.csv:924', 'results/t829/README.md'

# key, label, D, p as written, last digit of p, D decides, p decides, line
TABLE = [
    ('ZL_B', 'free', .097, .001, .001, True, False, 15),
    ('ZL_B', 'held', .043, .001, .001, True, True, 15),
    ('ZL_B', 'two', .019, .001, .001, True, False, 15),
    ('ZL_B', 'certain', .034, .001, .001, True, False, 15),
    ('IT_B', 'free', .093, .001, .001, True, False, 16),
    ('IT_B', 'held', .043, .001, .001, True, True, 16),
    ('IT_B', 'two', .024, .002, .001, True, False, 16),
    ('IT_B', 'certain', .043, .001, .001, False, False, 16),
    ('ZL_A', 'free', .066, .001, .001, True, False, 17),
    ('ZL_A', 'held', .033, .009, .001, False, False, 17),
    ('ZL_A', 'two', .025, .011, .001, False, False, 17),
    ('ZL_A', 'certain', .018, .11, .01, False, False, 17),
    ('IT_A', 'free', .075, .004, .001, False, False, 18),
    ('IT_A', 'held', .032, .020, .001, False, False, 18),
    ('IT_A', 'two', .032, .001, .001, False, False, 18),
    ('IT_A', 'certain', .032, .020, .001, False, False, 18),
]
for key, label, value, pvalue, unit, dd, pd, line in TABLE:
    source = '%s:%d' % (R, line)
    if dd:
        source = F + ' ' + source
    d(key, label, value, dd, source)
    p(key, label, pvalue, unit, pd, source)

for name, value, line in (('ZL', .44, 23), ('IT', .46, 23)):
    got = score[name + '_B']['held_over_free']
    add(name + ' held over free', value, got['ratio'], got['se'], .01, True, '%s %s:%d' % (F, R, line))

for name, dvalue, pvalue in (('ZL', .005, .32), ('IT', .003, .39)):
    d(name + '_B', 'placebo', dvalue, False, R + ':38')
    p(name + '_B', 'placebo', pvalue, .01, True, '%s %s:38' % (F, R))

for name in ('ZL', 'IT'):
    share = score[name + '_B']['held']['share']
    add(name + ' share that can move', .86, share, 0, .01, False, R + ':38')

for label, value in (('E2', .002), ('E3', -.003)):
    got = score['ZL_B']['held']
    add('ZL held ' + label, value, got[label], got['sd'] / math.sqrt(999), .001, False, R + ':63')


def count(name, theirs, mine, deciding, source):
    q = (mine + 1) / 202
    add(name, theirs, mine, math.sqrt(200 * q * (1 - q)), 0, deciding, source)


HELD = {'match': (.073, .077), 'junction': (.001, -.000), 'nothing': (.001, -.000),
        'drift': (.008, .007), 'line': (-.001, -.001), 'shorten': (-.001, -.000)}
for at, (arm, values) in enumerate(HELD.items()):
    line = '%s:%d' % (R, 31 + at)
    for name, value in zip(('ZL', 'IT'), values):
        got = gate[name][arm]
        count('%s gate %s supported' % (name, arm), 200 if arm == 'match' else 0, got['supported'],
              True, F + ' ' + line)
        add('%s gate %s held D' % (name, arm), value, got['held']['mean'], got['held']['se'], .001,
            False, line)
for name, free, two in (('ZL', .096, .046), ('IT', .098, .051)):
    count(name + ' gate junction free calls', 200, gate[name]['junction']['free_calls'], False, R + ':32')
    got = gate[name]['match']
    add(name + ' planted spread free D', free, got['free']['mean'], got['free']['se'], .001, False, R + ':48')
    add(name + ' planted spread two-glyph D', two, got['two']['mean'], got['two']['se'], .001, True,
        F + ' ' + R + ':48')

with open(os.path.join(out, 'checks.csv'), 'w', newline='') as f:
    w = csv.writer(f, lineterminator='\n')
    w.writerow(['name', 'T829', 'recount', 'tolerance', 'pass', 'deciding', 'source'])
    w.writerows(rows)
deciding = [r for r in rows if r[5] is True]
print(len(rows), 'rows,', len(deciding), 'deciding')
for r in rows:
    if r[4] == 'no':
        print('FAIL', r)
