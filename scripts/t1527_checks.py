"""Compare a recount against the values in T670's tables and F762.

usage: t1527_checks.py RECOUNT_JSON TARGET_TABLES_MD OUT_CSV
"""
import csv
import json
import math
import re
import sys
from pathlib import Path


def tables(path):
    out, title = {}, None
    for line in path.read_text().splitlines():
        if line.startswith('## '):
            title, header = line[3:], None
        elif line.startswith('|') and title:
            row = [c.strip() for c in line.strip('|').split('|')]
            if header is None:
                header = row
                out[title] = []
            elif not row[0].startswith('---'):
                out[title].append(dict(zip(header, row)))
    return out


def max_abs_normal_sd(k):
    """SD of the largest of k absolute standard normals, by integration."""
    step, first, second = .0005, 0.0, 0.0
    for i in range(int(10 / step)):
        x = (i + .5) * step
        above = 1 - math.erf(x / math.sqrt(2)) ** k
        first += above * step
        second += 2 * x * above * step
    return math.sqrt(second - first ** 2)


def half_digit(text):
    return .5 * 10 ** -(len(text.split('.')[1]) if '.' in text else 0)


def binomial_ses(target, own, n=20):
    if target in (0, n) or own in (0, n):
        p = (target + own + 1) / (2 * n + 2)
        return (math.sqrt(n * p * (1 - p)),) * 2
    return tuple(math.sqrt(x * (1 - x / n)) for x in (target, own))


class Checks:
    def __init__(self):
        self.rows = []

    def exact(self, name, target, own, deciding):
        if isinstance(own, bool):
            text = str(own)
        elif isinstance(own, str):
            text = own
        else:
            places = len(target.split('.')[1]) if '.' in target else 0
            text = f'{own:.{places}f}'
        ok = float(text) == float(target) if text[-1].isdigit() else text == target
        self.rows.append([name, target, text, 'exact', deciding, ok])

    def draw(self, name, target, own, se_target, se_own, deciding):
        tolerance = 4 * math.hypot(se_target, se_own) + half_digit(target)
        text = str(own) if isinstance(own, int) else f'{own:.6f}'
        self.rows.append([name, target, text, f'{tolerance:.6f}', deciding,
                          abs(own - float(target)) <= tolerance])


def main():
    data = json.loads(Path(sys.argv[1]).read_text())
    target = tables(Path(sys.argv[2]))
    cells, pooled = data['cells'], data['pooled']
    out = Checks()
    yn = {True: 'yes', False: 'no'}
    for row in target['Inventory']:
        name = row['Sample']
        deciding = yn[name.startswith('ZL3b')]
        for key, value in row.items():
            if key != 'Sample':
                out.exact(f'{name} {key}', value, cells[name]['inventory'][key], deciding)
    for row in target['Shuffle and plant checks']:
        name = row['Sample']
        own = cells[name]['checks']
        deciding = yn[name.startswith('ZL3b')]
        out.exact(f'{name} Null-SD', row['Null-SD'], own['Null-SD'], deciding)
        out.exact(f'{name} SE', row['SE'], own['SE'], deciding)
        tv, ov = float(row['Variance']), own['Variance']
        out.draw(f'{name} Mean', row['Mean'], own['Mean'], math.sqrt(tv / 200), math.sqrt(ov / 200), deciding)
        out.draw(f'{name} Variance', row['Variance'], ov, tv * math.sqrt(2 / 199), ov * math.sqrt(2 / 199), deciding)
        out.draw(f'{name} Mean-in-SE', row['Mean-in-SE'], own['Mean-in-SE'], 1, 1, deciding)
        for key in ('Continuing-hits', 'Final-hits'):
            quoted = name.startswith('ZL3b') or name == 'GC2a-B-filter'
            out.draw(f'{name} {key}', row[key], own[key], *binomial_ses(int(row[key]), own[key]), yn[quoted])

    spread = max_abs_normal_sd(6)
    row = target['Pooled standardized draws'][0]
    out.exact('pooled Draws', row['Draws'], pooled['Draws'], 'yes')
    tv, ov = float(row['Variance']), pooled['Variance']
    out.draw('pooled Mean', row['Mean'], pooled['Mean'], math.sqrt(tv / 1200), math.sqrt(ov / 1200), 'yes')
    out.draw('pooled Variance', row['Variance'], ov, tv * math.sqrt(2 / 1199), ov * math.sqrt(2 / 1199), 'yes')
    out.draw('pooled Max-abs-mean-in-SE', row['Max-abs-mean-in-SE'], pooled['Max-abs-mean-in-SE'], spread, spread, 'yes')
    for key in ('Shuffle-pass', 'Plant-pass'):
        out.exact(f'pooled {key}', row[key], pooled[key], 'yes')

    matched = [c['inventory']['Matched'] for c in cells.values()]
    out.exact('F762 matched paragraphs, lowest', '107', min(matched), 'yes')
    out.exact('F762 matched paragraphs, highest', '151', max(matched), 'yes')
    hits = [c['checks'][k] for c in cells.values() for k in ('Continuing-hits', 'Final-hits')]
    for label, value, own in (('lowest', 10, min(hits)), ('highest', 17, max(hits))):
        out.draw(f'F762 hits, {label}', str(value), own, *binomial_ses(value, own), 'yes')
    for name, key, value in (('ZL3b', 'Continuing-hits', 10), ('ZL3b', 'Final-hits', 16),
                             ('GC2a', 'Continuing-hits', 11), ('GC2a', 'Final-hits', 15)):
        own = cells[f'{name}-B-filter']['checks'][key]
        out.draw(f'F762 {name} filtered {key}', str(value), own, *binomial_ses(value, own), 'yes')
    out.draw('F762 pooled mean', '.016', pooled['Mean'], math.sqrt(.956257 / 1200), math.sqrt(ov / 1200), 'yes')
    out.draw('F762 variance', '.956', ov, .956257 * math.sqrt(2 / 1199), ov * math.sqrt(2 / 1199), 'yes')
    out.draw('F762 worst cell in SE', '1.53', pooled['Max-abs-mean-in-SE'], spread, spread, 'yes')
    out.exact('control outcome', 'control-failed',
              'control-failed' if pooled['Shuffle-pass'] and not pooled['Plant-pass'] else 'other', 'yes')

    zl = cells['ZL3b-B-filter']
    out.exact('README planted effect in filtered ZL shuffle SDs', '2.27', .3 / zl['checks']['Null-SD'], 'yes')
    for name, c in cells.items():
        inv = c['inventory']
        if name.endswith('all'):
            out.exact(f'README most ends unmatched without filter, {name}', 'True',
                      inv['Unmatched'] > inv['Finals'] / 2, yn[name.startswith('ZL3b')])
        widths = [abs(t[3] - t[1] - .6) + abs(t[4] - t[2] - .6) for t in c['trials']]
        out.exact(f'README intervals differ by .6, {name}', 'True', max(widths) < 1e-9, yn[name.startswith('ZL3b')])

    seen = {}
    for row in target['Planted page intervals']:
        name, trial = row['Sample'], int(row['Trial'])
        seen[name] = seen.get(name, 0) + 1
        sd = cells[name]['checks']['Null-SD']
        for index, key in enumerate(('Base', 'Continuing-low', 'Continuing-high', 'Final-low', 'Final-high')):
            out.draw(f'{name} trial {trial} {key}', row[key], cells[name]['trials'][trial - 1][index], sd, sd, 'no')
    for name in cells:
        out.exact(f'{name} trials per cell', '20', seen[name], yn[name.startswith('ZL3b')])

    chart = re.findall(r'<title>(\S+) · (\d+)/20</title>', Path(sys.argv[2]).with_name('t670.svg').read_text())
    if len(chart) != 12:
        raise ValueError('chart marks')
    for index, (name, value) in enumerate(chart):
        key = ('Continuing-hits', 'Final-hits')[index % 2]
        own = cells[name]['checks'][key]
        out.draw(f'chart {name} {key}', value, own, *binomial_ses(int(value), own), yn[name.startswith('ZL3b')])

    with open(sys.argv[3], 'w', newline='') as handle:
        writer = csv.writer(handle, lineterminator='\n')
        writer.writerow(['name', 'T670', 'recount', 'tolerance', 'deciding', 'pass'])
        writer.writerows([r[:5] + ['yes' if r[5] else 'no'] for r in out.rows])
    trial_rows = [r for r in out.rows if ' trial ' in r[0]]
    print('rows', len(out.rows), 'deciding', sum(r[4] == 'yes' for r in out.rows),
          'deciding fails', sum(r[4] == 'yes' and not r[5] for r in out.rows),
          'beside fails', sum(r[4] == 'no' and not r[5] for r in out.rows),
          'trial values identical', sum(f'{float(r[1]):.6f}' == r[2] for r in trial_rows), 'of', len(trial_rows))


if __name__ == '__main__':
    main()
