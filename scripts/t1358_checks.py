#!/usr/bin/env python3
"""Compare a recount's values.json with the printed T171 numbers. Usage: <values.json> <checks.csv>"""
import ast
import csv
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
T171 = 'results/t170_176.md'
T165 = 'results/t162_169.md'


def line(path, number):
    return (ROOT / path).read_text(encoding='utf-8').splitlines()[number - 1]


def cells(path, number):
    return [c.strip().replace('%', '').replace(',', '') for c in line(path, number).strip('|').split('|')]


def interpolate(r, curve):
    for (s0, r0), (s1, r1) in zip(curve, curve[1:]):
        if min(r0, r1) <= r <= max(r0, r1) and r0 != r1:
            return s0 + (s1 - s0) * (r - r0) / (r1 - r0)
    return 0.0 if r < curve[0][1] else 1.0


def targets():
    """(name, file:line, target, value key, half of the last printed digit, deciding)."""
    for number in range(15, 21):
        share, r = cells(T171, number)
        yield f'curve r at {share}%', f'{T171}:{number}', float(r), f'curve_{share}', .005, 'yes'
    text = line(T171, 22)
    found = re.search(r'commas: r ([\d.]+) -> about (\d+)% joins \(bootstrap (\d+)%-(\d+)%\); '
                      r'disputed spaces r ([\d.]+) -> (\d+)%', text)
    keys = ('comma_r', 'comma_share', 'boot_lo', 'boot_hi', 'one_r', 'one_share')
    names = ('comma r', 'comma share', 'bootstrap low', 'bootstrap high', 'one-only r', 'one-only share')
    for key, name, printed in zip(keys, names, found.groups()):
        share = key not in ('comma_r', 'one_r')
        value = float(printed) / 100 if share else float(printed)
        yield name, f'{T171}:22', value, key, .005, 'yes'
    for number, prefix in ((23, 'latin_0'), (24, 'latin_100'), (25, 'comma'), (26, 'one')):
        _, _, mark, space, within, r = cells(T165, number)
        for field, printed in (('mark', mark), ('space', space), ('within', within)):
            yield f'{prefix} excess {field}', f'{T165}:{number}', float(printed), f'{prefix}_{field}', .0005, 'no'
        if prefix.startswith('latin'):
            share = prefix.split('_')[1]
            yield f'control r at {share}%', f'{T165}:{number}', float(r), f'curve_{share}', .005, 'no'


def main():
    run = json.loads(Path(sys.argv[1]).read_text())
    reps, values, counts = run['reps'], run['values'], run['counts']
    rows = []
    for name, where, target, key, half, deciding in targets():
        value = values[key]
        tolerance = 4 * value['sd'] * math.sqrt(1 + 1 / reps) + half
        rows.append((name, where, target, f"{value['mean']:.4f}", f'{tolerance:.4f}',
                     abs(value['mean'] - target) <= tolerance, deciding))
    for name, number, got, deciding in (('comma spots', 25, counts['comma']['mark'], 'yes'),
                                        ('one-only spots', 26, counts['one']['mark'], 'yes'),
                                        ('Latin spots', 23, run.get('latin_spots', 1500), 'no')):
        target = int(cells(T165, number)[1])
        rows.append((name, f'{T165}:{number}', target, got, 'exact', got == target, deciding))

    printed = ast.literal_eval(line(T171, 24))
    curve = printed[4]
    reviewed = ast.literal_eval(line(T165, 30))
    for name, r, share in (('comma', reviewed['T164'], printed[0]), ('one-only', reviewed['T165'], printed[3])):
        got = interpolate(r, curve)
        rows.append((f'{name} share follows, percent', f'{T171}:24', round(share * 100), round(got * 100),
                     'exact', round(got * 100) == round(share * 100), 'yes'))
        rows.append((f'{name} share follows, 1e-12', f'{T171}:24', f'{share:.6f}', f'{got:.6f}',
                     '1e-12', abs(got - share) <= 1e-12, 'no'))

    if len(sys.argv) > 3:
        replay = json.loads(Path(sys.argv[3]).read_text())
        pairs = [(f'replay curve r at {round(s * 100)}%', f'{T171}:24', a[1], b[1])
                 for s, a, b in zip((c[0] for c in curve), curve, replay['curve'])]
        pairs += [(f'replay {key}', f'{T171}:24', printed[i], replay[key])
                  for i, key in ((0, 'comma_share'), (1, 'boot_lo'), (2, 'boot_hi'), (3, 'one_share'))]
        pairs += [('replay comma r', f'{T165}:30', reviewed['T164'], replay['comma']['r']),
                  ('replay one-only r', f'{T165}:30', reviewed['T165'], replay['one']['r'])]
        rows += [(name, where, f'{a:.12f}', f'{b:.12f}', '1e-12', abs(a - b) <= 1e-12, 'no')
                 for name, where, a, b in pairs]

    with open(sys.argv[2], 'w', newline='') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow(('name', 'file_line', 'T171', 'recount', 'tolerance', 'pass', 'deciding'))
        for row in rows:
            writer.writerow(row[:5] + ('yes' if row[5] else 'no', row[6]))
    failed = [row for row in rows if not row[5] and row[6] == 'yes']
    print(f"deciding {sum(r[6] == 'yes' for r in rows)}, failed {len(failed)}")
    for row in failed:
        print(f'  {row[0]}: {row[2]} vs {row[3]} +- {row[4]} ({row[1]})')


if __name__ == '__main__':
    main()
