"""T1719: merge the blind and reviewed-convention checks into checks.csv.
usage: python3 t1719_checks.py RESULTS_DIR
Failing rows get the line of the target value in results/t643/tables.md or README.md.
"""
import csv
import sys

T = 'results/t643/tables.md'
R = 'results/t643/README.md'
LINES = {
    'ZL3b': dict(A=7, B=8, pooled=9, ctl=18, secA=25, secB=26, res=27, readme_exp=9, readme_p=14, call=37),
    'IT2a': dict(A=10, B=11, pooled=12, ctl=19, secA=33, secB=34, res=35, readme_exp=10, readme_p=15, call=37),
}


def source(reading, row):
    L = LINES[reading]
    if row.startswith('section A') or row in ('A paragraphs', 'A lines'):
        return '%s:%d' % (T, L['A'])
    if row.startswith('section B') or row in ('B paragraphs', 'B lines'):
        return '%s:%d' % (T, L['B'])
    if row in ('pooled paragraphs', 'lines', 'movable paragraphs', 'variable paragraphs') or row.startswith('movable lines'):
        return '%s:%d' % (T, L['pooled'])
    if row in ('F section A', 'R section A'):
        return '%s:%d' % (T, L['secA'])
    if row in ('F section B', 'R section B'):
        return '%s:%d' % (T, L['secB'])
    if row in ('F pooled', 'R pooled', 'D pooled', 'exact pF', 'exact pD'):
        return '%s:%d' % (T, L['res'])
    if row in ('expected F', 'expected reverse'):
        return '%s:%d' % (R, L['readme_exp'])
    if row == 'call':
        return '%s:%d' % (T, L['call'])
    if row.startswith('control') or row.startswith('exact power'):
        return '%s:%d' % (T, L['ctl'])
    return ''


def main():
    d = sys.argv[1]
    rows = []
    for stage, fn in (('blind', 'blind.csv'), ('reviewed', 'checks_rev_keep.csv')):
        with open(d + '/' + fn) as fh:
            for i, r in enumerate(csv.reader(fh)):
                if i == 0:
                    continue
                reading, row, target, mine, tol, res, dec = r
                src = source(reading, row) if res == 'fail' else ''
                rows.append((stage, reading, row, target, mine, tol, res, dec, src))
    with open(d + '/checks.csv', 'w', newline='') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(('stage', 'reading', 'row', 'target', 'mine', 'tolerance', 'result', 'deciding', 'source'))
        w.writerows(rows)
    for stage in ('blind', 'reviewed'):
        sel = [r for r in rows if r[0] == stage]
        dec = [r for r in sel if r[7] == 'yes']
        print(stage, 'rows', len(sel), 'deciding', len(dec), 'deciding fails', sum(r[6] == 'fail' for r in dec),
              'calibration fails', sum(r[6] == 'fail' for r in sel if r[7] != 'yes'))


main()
