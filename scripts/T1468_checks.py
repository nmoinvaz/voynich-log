"""Compare T419d's report, F460 and the T419d2 table with the recount. Usage: T1468_checks.py REPO RECOUNT.csv OUT.csv"""
import csv
import math
import pathlib
import re
import sys

REPO = pathlib.Path(sys.argv[1])
N = 200
own = {}
for row in csv.DictReader(open(sys.argv[2])):
    own.setdefault((row['cell'], row['measure'], row['text']), {})[row['stat']] = (
        row['value'] if row['stat'] == 'letter' else float(row['value']))
checks = []


def places(printed):
    return len(printed.split('.')[1]) if '.' in printed else 0


def exact(name, printed, value, deciding):
    d = places(printed)
    ok = round(value, d) == round(float(printed), d)
    checks.append((name, printed, f'{value:.{d + 2}f}', 'exact', deciding, ok))


def near(name, printed, value, se, deciding):
    tol = 4 * math.sqrt(2) * se + 0.5 * 10 ** -places(printed)
    ok = abs(float(printed) - value) <= tol
    checks.append((name, printed, f'{value:.{places(printed) + 2}f}', f'{tol:.6f}', deciding, ok))


def same(name, target, value, deciding):
    checks.append((name, target, value, 'exact', deciding, target == value))


def se_delta(c, control=''):
    if not control:
        return c['spread'] / math.sqrt(N)
    return math.hypot(c[f'{control}_draw_sd'], c[f'{control}_spread'] / math.sqrt(N))


def se_z(c, control=''):
    if not control:
        return math.sqrt(1 / N + c['z'] ** 2 / (2 * (N - 1)))
    ratio = c[f'{control}_draw_sd'] / c[f'{control}_spread']
    return math.sqrt(ratio ** 2 + 1 / N + c[f'{control}_z'] ** 2 / (2 * (N - 1)))


def table_row(name, key, tokens, raw, delta, z, deciding):
    c = own[key]
    exact(f'{name} tokens', tokens, c['tokens'], deciding)
    exact(f'{name} raw r', raw, c['raw'], deciding)
    near(f'{name} Delta', delta, c['delta'], se_delta(c), deciding)
    near(f'{name} z', z, c['z'], se_z(c), deciding)


def call(key, naturals):
    c = own[key]
    lowest = min(own[(key[0], naturals, n)]['delta'] for n in ('Latin', 'Italian', 'German'))
    if c['delta'] <= -.05 and c['z'] <= -3 and c['delta'] < lowest:
        return 'budget'
    return 'no budget' if c['z'] > -2 else 'undecided'


def passes(c):
    return c['plant_delta'] <= -.05 and c['plant_z'] <= -3 and abs(c['shuffle_z']) < 2


def cells(line):
    return [x.strip() for x in line.strip().strip('|').split('|')]


report = (REPO / 'results/t419d/t419d.md').read_text().splitlines()
for number, line in enumerate(report, 1):
    if not line.startswith('| '):
        continue
    f = cells(line)
    if len(f) == 7 and f[0] in ('A', 'B'):
        cell, label, text = f[0], f[1], f[2].replace('Voynich ', '')
        short = 'M1' if label.startswith('M1') else 'M2' + {'e': 'e', 'i': 'i', 's': ''}[label[3]]
        table_row(f't419d.md:{number} {cell} {short} {text}', (cell, short, text), *f[3:], True)
    elif len(f) == 5 and f[0][:2] in ('ZL', 'IT'):
        edition, cell = f[0].split()
        short = 'M1' if f[1].startswith('M1') else 'M2' + f[1][3]
        c = own[(cell, short, edition)]
        name = f't419d.md:{number} {cell} {short} {edition}'
        for control, printed in (('plant', f[2]), ('shuffle', f[3])):
            delta, z = re.match(r'(\S+) \((\S+)\)', printed).groups()
            near(f'{name} {control} Delta', delta, c[f'{control}_delta'], se_delta(c, control), True)
            near(f'{name} {control} z', z, c[f'{control}_z'], se_z(c, control), True)
        same(f'{name} controls', f[4], 'pass' if passes(c) else 'FAIL', True)

verdict_line = next(x for x in report if x.startswith('Verdict:'))
for cell in 'AB':
    for short, label in (('M1', 'M1 closer vs body'), ('M2e', 'M2 e-run vs frame'), ('M2i', 'M2 i-run vs frame')):
        target = re.search(f'{cell} {label}: ([^;.]*(?:IT2a[^;)]*\\))?)', verdict_line)[1]
        naturals = 'M1' if short == 'M1' else 'M2'
        if not all(passes(own[(cell, short, e)]) for e in ('ZL', 'IT')):
            got = 'control-failed'
        else:
            a, b = (call((cell, short, e), naturals) for e in ('ZL', 'IT'))
            got = a if a == b else f'undecided (ZL {a}, IT2a {b})'
        same(f't419d.md verdict {cell} {short}', target, got, True)


def span(name, keys, stat, low, high, deciding, bound=None):
    """Check both printed ends of a range against the recount rows that give them."""
    found = sorted((own[k][stat], k) for k in keys)
    ends = {low: found[0], high: found[-1]} if float(low) <= float(high) else {low: found[-1], high: found[0]}
    for printed, (value, key) in ends.items():
        c = own[key]
        near(f'{name} end {printed}', printed, value, se_delta(c) if stat == 'delta' else se_z(c), deciding)


voy = [(c, 'M1', e) for c in 'AB' for e in ('ZL', 'IT')]
nat = [(c, 'M1', n) for c in 'AB' for n in ('Latin', 'Italian', 'German')]
span('F460 M1 Delta', voy, 'delta', '-0.19', '-0.21', True)
span('F460 M1 z', voy, 'z', '-27', '-51', True)
span('F460 M1 natural Delta', nat, 'delta', '-0.09', '-0.17', True)
for edition, delta, z in (('ZL', '-0.13', '-11'), ('IT', '-0.14', '-12')):
    c = own[('B', 'M2i', edition)]
    near(f'F460 B i-minim Delta {edition}', delta, c['delta'], se_delta(c), True)
    near(f'F460 B i-minim z {edition}', z, c['z'], se_z(c), True)
keys = [(c, m, e) for c in 'AB' for m in ('M1', 'M2e', 'M2i') for e in ('ZL', 'IT')]
same('F460 planted budget found in cells', 12,
     sum(own[k]['plant_delta'] <= -.05 and own[k]['plant_z'] <= -3 for k in keys), True)
top = max(keys, key=lambda k: abs(own[k]['shuffle_z']))
worst = abs(own[top]['shuffle_z'])
tol = 4 * math.sqrt(2) * se_z(own[top], 'shuffle') + 0.05
checks.append(('F460 shuffle-only largest |z|', '<=1.9', f'{worst:.3f}', f'{tol:.6f}', True, worst <= 1.9 + tol))

voy = [(c, 'M1b', e) for c in 'AB' for e in ('ZL', 'IT')]
span('F460 start-fixed Delta', voy, 'delta', '-0.08', '-0.09', False)
span('F460 start-fixed z', voy, 'z', '-13', '-22', False)
span('F460 start-fixed natural Delta', [(c, m, n) for c in 'AB' for m in ('M1b', 'M2b') for n in ('Latin', 'Italian', 'German')],
     'delta', '-0.00', '-0.05', False)
for edition in ('ZL', 'IT'):
    c = own[('B', 'M2bi', edition)]
    near(f'F460 B i-minim start-fixed Delta {edition}', '-0.02', c['delta'], se_delta(c), False)
for word, printed in (('aiin', '1.89'), ('daiin', '1.71'), ('okaiin', '1.63'), ('qokaiin', '1.55')):
    exact(f'F460 B mean i-run {word} ZL', printed, own[('B', 'minims', 'ZL')][word], False)

for number, line in enumerate((REPO / 'results/t419d2/t419d2.md').read_text().splitlines(), 1):
    f = cells(line) if line.startswith('| ') else []
    if len(f) == 7 and f[0] in ('A', 'B'):
        cell, label, text = f[0], f[1], f[2].replace('Voynich ', '')
        short = label.split()[0]
        if short == 'M2b' and text in ('ZL', 'IT'):
            short += label[4]
        elif short == 'M2b':
            same(f't419d2.md:{number} {cell} {text} letter', label.split()[3], own[(cell, 'letter', text)]['letter'], False)
        table_row(f't419d2.md:{number} {cell} {short} {text}', (cell, short, text), *f[3:], False)

with open(sys.argv[3], 'w', newline='') as f:
    out = csv.writer(f, lineterminator='\n')
    out.writerow(['name', 'T419', 'recount', 'tolerance', 'deciding', 'pass'])
    for name, target, value, tol, deciding, ok in checks:
        out.writerow([name, target, value, tol, 'yes' if deciding else 'no', 'pass' if ok else 'fail'])
for flag in (True, False):
    part = [c for c in checks if c[4] == flag]
    print('deciding' if flag else 'not deciding', sum(c[5] for c in part), 'of', len(part))
for c in checks:
    if not c[5]:
        print('FAIL', *c)
