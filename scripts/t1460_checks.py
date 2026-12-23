"""Compare every number of T413a, T413a2 and F437 with results/t1460/recount.csv.
Usage (from the repository root): t1460_checks.py"""
import csv
import math
import re

OUT = 'results/t1460'
ROWS = {
    'Latin, labels from other pages (negative)': 'latin_neg',
    'Latin, 25% of labels from own page (positive)': 'latin_25',
    'Latin, 10% from own page (descriptive)': 'latin_10',
}
for k in ('ZL', 'IT2a'):
    for label, lang in (('A+B', 'AB'), ('A', 'A'), ('B', 'B')):
        ROWS[f'Voynich {k} {label}'] = f'{k}_{lang}'
        ROWS[f'Voynich {k} {label}, pages within 3 (descriptive)'] = f'{k}_{lang}_near'
    ROWS[f'Voynich {k} labels as written'] = f'a2_{k}_written'
    for label, name in (('section draw', 'section'), ('plant 10%', 'plant10'), ('plant 25%', 'plant25')):
        ROWS[f'{k}, {label}'] = f'a2_{k}_{name}'
DECIDING = {'latin_neg', 'latin_25', 'ZL_AB', 'ZL_A', 'ZL_B', 'IT2a_AB', 'IT2a_A', 'IT2a_B'}

got = {(r['row'], r['name']): (float(r['value']), float(r['sd']))
       for r in csv.DictReader(open(f'{OUT}/recount.csv'))}
checks = []


def check(where, row, name, printed, deciding):
    value, spread = got[row, name]
    if name in ('labels', 'pages', 'nopool'):
        tol, passed = 'exact', value == int(printed)
    else:
        places = len(printed.split('.')[1])
        half = .5 * 10 ** -places
        if spread:
            bound = 4 * math.sqrt(2) * spread + half
            tol, passed = f'{bound:.4f}', abs(value - float(printed)) <= bound
        else:
            tol, passed = 'exact', f'{value:.{places}f}' == f'{float(printed):.{places}f}'
    checks.append((where, f'{row}.{name}', printed, f'{value:.6g}', f'{spread:.4g}', tol,
                   'yes' if passed else 'NO', 'yes' if deciding else 'no'))


seen = {}
for path in ('results/t413a/t413a.md', 'results/t413a/t413a2.md'):
    for number, line in enumerate(open(path), 1):
        cells = [c.strip() for c in line.split('|')]
        if len(cells) < 8 or cells[1] not in ROWS:
            continue
        where, row = f'{path}:{number}', ROWS[cells[1]]
        deciding = row in DECIDING
        check(where, row, 'labels', cells[2], deciding)
        check(where, row, 'pages', cells[3], deciding)
        for name, cell in zip(('L_lab', 'L_txt', 'R'), cells[4:7]):
            point, lo, hi = re.fullmatch(r'([\d.]+) \(([\d.]+)-([\d.]+)\)', cell).groups()
            check(where, row, name, point, deciding)
            check(where, row, name + '_lo', lo, deciding)
            check(where, row, name + '_hi', hi, deciding)
        if (row, 'nopool') in got:
            note = re.search(r'<!-- (\d+) labels without a pool -->', line)
            check(where, row, 'nopool', note.group(1) if note else '0', deciding)
        seen[row] = where
assert set(seen) == set(ROWS.values()), set(ROWS.values()) ^ set(seen)

where = next(f'findings.csv:{n}' for n, line in enumerate(open('findings.csv'), 1) if line.startswith('F437,'))
for row, name, printed, deciding in (
        ('ZL_AB', 'L_lab', '1.09', True), ('ZL_AB', 'L_lab_lo', '.91', True), ('ZL_AB', 'L_lab_hi', '1.29', True),
        ('IT2a_AB', 'L_lab', '1.08', True), ('IT2a_AB', 'L_lab_lo', '.92', True), ('IT2a_AB', 'L_lab_hi', '1.30', True),
        ('latin_25', 'R', '.76', True), ('latin_25', 'R_lo', '.55', True), ('latin_25', 'R_hi', '1.12', True),
        ('latin_neg', 'L_txt', '3.2', True), ('ZL_AB', 'L_txt', '1.0', True), ('IT2a_B', 'L_txt', '1.1', False),
        ('a2_ZL_section', 'L_lab', '1.15', False), ('a2_IT2a_section', 'L_lab', '1.05', False),
        ('a2_ZL_plant10', 'L_lab', '1.98', False), ('a2_IT2a_plant10', 'L_lab', '1.69', False)):
    check(where, row, name, printed, deciding)

voynich = [got[r, 'L_txt'][0] for r in DECIDING if not r.startswith('latin')]
for name, value, passed in (
        ('control.negative_supported', 'False', not (got['latin_neg', 'L_lab_lo'][0] > 1 and got['latin_neg', 'R_lo'][0] > 1)),
        ('control.positive_supported', 'False', not (got['latin_25', 'L_lab_lo'][0] > 1 and got['latin_25', 'R_lo'][0] > 1)),
        ('call.ZL', 'undecided', not got['ZL_AB', 'R_lo'][0] > 1 and got['ZL_AB', 'R_hi'][0] >= 1.2),
        ('call.IT2a', 'undecided', not got['IT2a_AB', 'R_lo'][0] > 1 and got['IT2a_AB', 'R_hi'][0] >= 1.2),
        ('verdict', 'control-failed', not (got['latin_25', 'L_lab_lo'][0] > 1 and got['latin_25', 'R_lo'][0] > 1)),
        ('F437.voynich_L_txt_within_1.0_to_1.2', f'{min(voynich):.2f} to {max(voynich):.2f}',
         0.95 <= min(voynich) and max(voynich) < 1.25)):
    checks.append(('results/t413a/t413a.md:23' if name != 'F437.voynich_L_txt_within_1.0_to_1.2' else where,
                   name, value, value if passed else 'differs', '0', 'exact', 'yes' if passed else 'NO', 'yes'))

with open(f'{OUT}/checks.csv', 'w', newline='') as f:
    w = csv.writer(f, lineterminator='\n')
    w.writerow(('where', 'name', 'T413', 'recount', 'sd', 'tolerance', 'pass', 'deciding'))
    w.writerows(checks)
print('checks', len(checks), 'deciding', sum(c[7] == 'yes' for c in checks), 'failed', sum(c[6] == 'NO' for c in checks))
