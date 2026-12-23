"""Compare the recount with T700 item 11 and F784. Usage: t1505_compare.py RECOUNT.json T700_RESULTS OUT.csv"""
import csv
import json
import re
import sys

R = json.load(open(sys.argv[1]))
T = sys.argv[2]
rows = []


def load(name):
    return json.load(open(f'{T}/{name}'))


def add(name, theirs, ours, tol, deciding, ok=None):
    if ok is None:
        ok = theirs == ours if tol == 'exact' else abs(theirs - ours) <= tol
    fmt = lambda v: f'{v:.6g}' if isinstance(v, float) else v
    rows.append([name, fmt(theirs), fmt(ours), fmt(tol), 'yes' if deciding else 'no', 'pass' if ok else 'FAIL'])


def value(name, theirs, ours, deciding):
    add(name, theirs, ours, 5e-7, deciding)


def draw(name, theirs, ours, se, deciding, half_digit=0.0):
    add(name, theirs, ours, 4 * 2 ** .5 * se + half_digit, deciding)


def count(name, kt, ko, deciding, n=20):
    if kt in (0, n) or ko in (0, n):
        p = (kt + ko + 1) / (2 * n + 2)
        var = 2 * p * (1 - p) / n
    else:
        var = sum(k / n * (1 - k / n) / n for k in (kt, ko))
    add(name, kt, ko, 4 * var ** .5 * n + .5, deciding)


repro, cal, greedy = load('repro.json'), load('calibration.json'), load('explore_greedy_f.json')
for r in ('ZL3b', 'IT2a'):
    me = R[r]
    for s in 'GF':
        value(f'{r} pooled {s}', repro[r][s], me['pooled'][s]['value'], True)
        draw(f'{r} pooled {s} bar', repro[r][f'{s}_bar'], me['pooled_bars'][s], me['pooled_bars_se'][s], False)
        gate, score = load(f'gate_{r}_{s}.json'), load(f'score_{r}_{s}.json')
        for h, t in gate.items():
            g, o = me['groups'][h], me['groups'][h][s]
            k = f'{r} {s} hand {h}'
            add(f'{k} gate lines', t['lines'], g['lines'], 'exact', True)
            add(f'{k} gate n', t['n'], o['n'], 'exact', True)
            draw(f'{k} gate bar', t['bar'], o['bar'], o['bar_se'], True)
            count(f'{k} half of 20', t['half'], o['half'], True)
            count(f'{k} full of 20', t['full'], o['full'], False)
            count(f'{k} removed of 20', t['removed'], o['removed'], False)
            if 'greedy_lo_above_0' in t:
                count(f'{k} greedy lower end above 0', t['greedy_lo_above_0'], o['greedy_lo_above_0'], False)
            add(f'{k} testable', t['testable'], o['testable'], 'exact', True)
            x = score[h]
            add(f'{k} score lines', x['lines'], g['p0'], 'exact', True)
            if 'value' not in x:
                add(f'{k} skipped', True, 'score' not in o, 'exact', True)
                continue
            q = o['score']
            add(f'{k} score n', x['n'], q['n'], 'exact', True)
            value(f'{k} value', x['value'], q['value'], True)
            draw(f'{k} lower end', x['lo'], q['lo'], q['lo_se'], True)
            draw(f'{k} upper end', x['hi'], q['hi'], q['hi_se'], True)
            draw(f'{k} score bar', x['bar'], o['bar'], o['bar_se'], True)
            add(f'{k} positive', x['positive'], q['positive'], 'exact', True)
    for x, table in greedy[r].items():
        value(f'{r} greedy table {x} observed F', table.pop('observed'),
              me['pooled']['F']['value'] if x == 'pooled' else me['groups'][x]['F']['score']['value'], False)
        for n, v in table.items():
            draw(f'{r} greedy table {x} {n} F', v, me['greedy'][x][n], me['greedy'][x + ' se'][n], False)

for s in 'GF':
    mine = R['ZL3b']['calibration'][s]
    half, full = cal[s]['half'], cal[s]['full']
    base = cal[s]['greedy_level' if s == 'G' else 'threshold_level']
    draw(f'calibration {s} half share', half['share'], mine['share'], mine['share_se'], False)
    draw(f'calibration {s} half attained', half['attained'], mine['attained'], mine['attained_se'], False)
    draw(f'calibration {s} removed level', base, mine['removed'], mine['removed_se'], False)
    draw(f'calibration {s} full level', full['attained'], mine['full'], mine['full_se'], False)
    bar_se = R['ZL3b']['pooled_bars_se']['G'] if s == 'G' else mine['removed_se'] / 2
    draw(f'calibration {s} half target', half['target'], mine['target'], bar_se, False)
add('calibration F k', cal['F']['half']['k'], 5, 'exact', False)

# the rounded figures of README.md
readme = open(f'{T}/README.md').read()
num = r'([+-]?\d*\.\d+)'
cell = re.compile(rf'{num} \({num}, {num}\), {num}')
reading = None
for line in readme.splitlines():
    if line.startswith('### '):
        reading = line[4:]
    cells = [c.strip() for c in line.split('|')[1:-1]]
    if reading and len(cells) == 6 and cells[0] in '1235' and cells[0]:
        for s, c in (('G', cells[4]), ('F', cells[5])):
            o = R[reading]['groups'][cells[0]][s]
            v, lo, hi, bar = (float(a) for a in cell.match(c).groups())
            k = f'README {reading} {s} hand {cells[0]}'
            add(f'{k} value', v, round(o['score']['value'], 2), 'exact', True)
            draw(f'{k} lower end', lo, o['score']['lo'], o['score']['lo_se'], True, .005)
            draw(f'{k} upper end', hi, o['score']['hi'], o['score']['hi_se'], True, .005)
            draw(f'{k} bar', bar, o['bar'], o['bar_se'], True, .005)
    if len(cells) == 7 and cells[0] in ('G', 'F'):
        for h, c in zip(('1', '2', '3', '5', 'A-1'), cells[2:]):
            half, full = (int(a) for a in c.split(' / '))
            count(f'README {cells[1]} {cells[0]} hand {h} half', half, R[cells[1]]['groups'][h][cells[0]]['half'], True)
            count(f'README {cells[1]} {cells[0]} hand {h} full', full, R[cells[1]]['groups'][h][cells[0]]['full'], False)

zl, it = R['ZL3b'], R['IT2a']
for h, t in zip('123', (19, 18, 19)):
    count(f'F784 ZL F half hand {h}', t, zl['groups'][h]['F']['half'], True)
for h, t in zip('123', (12, 17, 15)):
    count(f'F784 IT2a F half hand {h}', t, it['groups'][h]['F']['half'], True)
for h, t in zip('123', (2, 1, 2)):
    count(f'F784 ZL G half hand {h} (1-2)', t, zl['groups'][h]['G']['half'], True)
add('F784 pooled G', -.115, round(zl['pooled']['G']['value'], 3), 'exact', True)
add('F784 pooled F', .218, round(zl['pooled']['F']['value'], 3), 'exact', True)
draw('README F full level .16', .16, zl['calibration']['F']['full'], zl['calibration']['F']['full_se'], False, .005)
draw('README G planted .20', .20, zl['calibration']['G']['target'], zl['pooled_bars_se']['G'], False, .005)
draw('README G bar .26', .26, zl['pooled_bars']['G'], zl['pooled_bars_se']['G'], False, .005)
add('README A without hand 1 lines', 80, zl['groups']['A-1']['lines'], 'exact', False)
add('README hand 4 under 50 paragraph lines', True, zl['groups']['4']['lines'] < 50, 'exact', False)
add('item 11 call ZL3b', 'shared', zl['calls']['item11'], 'exact', True)
add('item 11 call IT2a', 'untestable', it['calls']['item11'], 'exact', True)
for r, f in (('ZL3b', 'shared'), ('IT2a', 'untestable')):
    add(f'{r} F call', f, R[r]['calls']['F'], 'exact', True)
    add(f'{r} G call', 'untestable', R[r]['calls']['G'], 'exact', True)

def where(name):
    """file:line of a failing T700 figure"""
    p = 'results/t700/'
    if m := re.fullmatch(r'(\w+) G hand A-1 (lower|upper) end', name):
        return f'{p}score_{m[1]}_G.json:{52 if m[2] == "lower" else 53}'
    if m := re.fullmatch(r'ZL3b F hand (\d) testable', name):
        return f'{p}gate_ZL3b_F.json:{9 * int(m[1])}'
    return p + {'README IT2a G hand 5 value': 'README.md:62', 'README hand 4 under 50 paragraph lines': 'README.md:40',
                'item 11 call ZL3b': 'README.md:23', 'ZL3b F call': 'README.md:21'}[name]


rows = [r + [where(r[0]) if r[5] != 'pass' else ''] for r in rows]
with open(sys.argv[3], 'w', newline='') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(['name', 'T700', 'recount', 'tolerance', 'deciding', 'pass', 'where'])
    w.writerows(rows)
deciding = [r for r in rows if r[4] == 'yes']
print('rows', len(rows), 'deciding', len(deciding), 'deciding failed', sum(r[5] != 'pass' for r in deciding),
      'other failed', sum(r[5] != 'pass' for r in rows if r[4] == 'no'))
for r in rows:
    if r[5] != 'pass':
        print(*r[:7])
