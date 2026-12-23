"""Compare F727 and T644's tables with the recount: t1341_checks.py <results/t1341> <out dir>"""
import csv
import json
import math
import sys
from pathlib import Path

HERE = Path(sys.argv[1]).resolve()
ROOT = HERE.parents[1]
OUT = Path(sys.argv[2])
DRAWS = 5000
READINGS = ('ZL3b', 'IT2a')
rows = []


def load(name):
    return json.loads((HERE / name).read_text())


values, stream = load('values.json'), load('stream.json')
finding = next(f'findings.csv:{n}' for n, line in enumerate((ROOT / 'findings.csv').read_text().split('\n'), 1)
               if line.startswith('F727,'))


def add(name, target, mine, tolerance, ok, deciding, where, other=''):
    rows.append({'name': name, 'T644': target, 'recount': mine, 'tolerance': tolerance,
                 'pass': 'yes' if ok else 'NO', 'deciding': 'yes' if deciding else 'no', 'where': where,
                 'reviewed_draw_order': other})


def half(text):
    mantissa, _, exponent = text.lower().partition('e')
    if '.' not in mantissa:
        return .5 * 10 ** int(exponent) if exponent else 0
    return .5 * 10 ** (int(exponent or 0) - len(mantissa.split('.')[1]))


def number(name, text, mine, deciding, where, tolerance=None, other=''):
    tolerance = half(text) if tolerance is None else tolerance
    ok = abs(mine - float(text)) <= tolerance * (1 + 1e-9)
    add(name, text, f'{mine:.10g}', f'{tolerance:.4g}', ok, deciding, where,
        '' if other == '' else f'{other:.10g}')


def p_tol(p, text):
    """4 SE of the difference of two 5,000-draw estimates, plus half the last digit."""
    q = (round(p * (DRAWS + 1) - 1) + 1) / (DRAWS + 1)
    return 4 * math.sqrt(2 * q * (1 - q) / DRAWS) + half(text)


def count_tol(k, n=20):
    q = (k + 1) / (n + 2)
    return 4 * math.sqrt(2 * n * q * (1 - q)) + .5


def truth(name, ok, detail, deciding=True, where=finding, other=''):
    add(name, 'true', detail, 'boolean', ok, deciding, where, other)


F727 = {'ZL3b': {'D': ('40', '-1', '3'), 'orient': '2.0e-6', 'drift': '14.1'},
        'IT2a': {'D': ('39', '-1', '-1'), 'orient': '1.3e-6', 'drift': '12.8'}}

call = {}
for reading in READINGS:
    mine, same, want = values[reading]['q-ch'], stream[reading]['q-ch'], F727[reading]
    control = values[reading]['controls']
    for lag, text in enumerate(want['D'], 1):
        number(f'{reading} D{lag}', text, mine[f'D{lag}'], True, finding)
    number(f'{reading} orientation p', want['orient'], mine['p_orient'], True, finding)
    number(f'{reading} block p', '.0002', mine['p_block'], True, finding, p_tol(mine['p_block'], '.0002'),
           same['p_block'])
    q = (mine['hits_block'] + 1) / (DRAWS + 1)
    number(f'{reading} block draws reaching D', '0', mine['hits_block'], True, finding,
           4 * math.sqrt(2 * DRAWS * q * (1 - q)) + .5, same['hits_block'])
    for unit in ('page', 'quire'):
        for test in ('orientation', 'block'):
            p, group = mine[f'omit_{unit}']['worst'][test]
            truth(f'{reading} {test} p < .001 without any one {unit}', p < .001, f'max {p:.3g} ({group})',
                  other=f"{same[f'omit_{unit}']['worst'][test][0]:.6g}")
    for pair in ('o-q', 'd-q'):
        got = values[reading][pair]
        truth(f'{reading} {pair} rate highest at one line', got['rate1'] > max(got['rate2'], got['rate3']),
              ' '.join(f"{got[f'rate{k}']:.5f}" for k in (1, 2, 3)))
    ordered = control['ordered']['joint']
    number(f'{reading} ordered plants called', '20', ordered, True, finding, count_tol(ordered))
    best = max(control['drift_table'], key=lambda row: row['mean_D'])
    number(f'{reading} drift largest mean D', want['drift'], best['mean_D'], True, finding,
           4 * math.sqrt(2) * best['se_D'] + .05,
           max(row['mean_D'] for row in stream[reading]['drift_table']))
    drift = control['drift']['joint']
    number(f'{reading} drift controls called', '0', drift, True, finding, count_tol(drift))
    truth(f'{reading} gates: ordered >= 18 and drift <= 1', ordered >= 18 and drift <= 1, f'{ordered} and {drift}')
    rates = [mine[f'rate{k}'] for k in (1, 2, 3)]
    call[reading] = (mine['p_orient'] < .01 and mine['p_block'] < .01 and rates[0] > max(rates[1:])
                     and ordered >= 18 and drift <= 1)
    truth(f'{reading} immediate-neighbor call', call[reading],
          f"orientation {mine['p_orient']:.2g}, block {mine['p_block']:.2g}, rates " +
          ' '.join(f'{r:.5f}' for r in rates))

section = ''
for n, line in enumerate((ROOT / 'results/t644/tables.md').read_text().split('\n'), 1):
    if line.startswith('## '):
        section = line[3:]
    cells = [c.strip() for c in line.strip('|').split('|')] if line.startswith('|') else []
    if not cells or cells[0] not in READINGS:
        continue
    reading, where = cells[0], f'results/t644/tables.md:{n}'
    control = values[reading]['controls']
    if section.startswith('Pooled'):
        pair = f'{cells[1]}-{cells[2]}'
        mine, same = values[reading][pair], stream[reading][pair]
        for key, text in zip(('F1', 'D1', 'D2', 'D3', 'rate1', 'rate2', 'rate3'), cells[3:10]):
            number(f'{reading} {pair} {key}', text, mine[key], False, where)
        number(f'{reading} {pair} p-orient', cells[10], mine['p_orient'], False, where)
        for key, text in zip(('p_block', 'p_distance2', 'p_distance3'), cells[11:14]):
            number(f'{reading} {pair} {key}', text, mine[key], False, where, p_tol(mine[key], text), same[key])
    elif section.startswith('Largest'):
        unit, test = cells[1].lower(), {'Orientation': 'orientation', 'Blocks': 'block',
                                        'Distance-2': 'distance2', 'Distance-3': 'distance3'}[cells[3]]
        mine, same = (v[reading]['q-ch'][f'omit_{unit}'] for v in (values, stream))
        number(f'{reading} {unit} groups ({test})', cells[2], mine['groups'], False, where)
        p, group = mine['worst'][test]
        tolerance = None if test == 'orientation' else p_tol(p, cells[5])
        number(f'{reading} largest {test} p without one {unit} (T644 names {cells[4]}, recount {group})',
               cells[5], p, False, where, tolerance, '' if test == 'orientation' else same['worst'][test][0])
    elif section.startswith('Unconditioned'):
        s = float(cells[1])
        if len(cells) > 4 and cells[4] == 'yes':
            d1 = stream[reading]['q-ch']['D1']
            best = min(stream[reading]['drift_table'], key=lambda r: (abs(r['mean_D'] - d1), -r['strength']))
            number(f'{reading} chosen drift strength (reviewed draw order)', cells[1], best['strength'], False, where,
                   0, control['drift_chosen'])
        mine = next(r for r in control['drift_table'] if r['strength'] == s)
        same = next(r for r in stream[reading]['drift_table'] if r['strength'] == s)
        number(f'{reading} drift {cells[1]} mean F (reviewed draw order)', cells[2], same['mean_F'], False, where)
        number(f'{reading} drift {cells[1]} mean D', cells[3], mine['mean_D'], False, where,
               4 * math.sqrt(2) * mine['se_D'] + half(cells[3]), same['mean_D'])
    elif section.startswith('Controls'):
        got = control[cells[1]]
        for key, text in zip(('orientation', 'blocks', 'distance', 'joint'), cells[2:6]):
            number(f'{reading} {cells[1]} controls {key}', text, got.get(key, 0), False, where,
                   count_tol(got.get(key, 0)))

with open(OUT / 'checks.csv', 'w', newline='') as handle:
    writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)

deciding = [r for r in rows if r['deciding'] == 'yes']
failed = [r for r in deciding if r['pass'] == 'NO']
print(f"deciding {len(deciding)}, failed {len(failed)}; beside {len(rows) - len(deciding)}, "
      f"failed {sum(r['pass'] == 'NO' for r in rows if r['deciding'] == 'no')}")
for r in rows:
    if r['pass'] == 'NO':
        print(' ', r['name'], r['T644'], r['recount'], r['where'])
print('verdict', 'supported' if not failed and all(call.values()) else 'refuted')
