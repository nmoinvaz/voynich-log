#!/usr/bin/env python3
"""Compare every number in F780 and t701.md with the recount. Usage: t1258_checks.py OUT.csv"""
import csv
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MINE = json.loads((ROOT / 'results/t1258/recount.json').read_text())
T701 = 'results/t701/t701.md'
rows = []


def check(name, theirs, mine, tolerance=None, ok=None):
    if ok is None:
        ok = theirs == mine if tolerance is None else abs(float(theirs) - float(mine)) <= tolerance + 1e-12
    rows.append((name, theirs, mine, 'exact' if tolerance is None else f'{tolerance:.5f}', 'yes' if ok else 'no'))


def binomial(q):
    return 3 * math.sqrt(20 * q * (1 - q))


def p_tolerance(p):
    return 3 * math.sqrt(p * (1 - p) / 10000) + 5e-5


def table_checks():
    reading = table = None
    for number, line in enumerate((ROOT / T701).read_text().splitlines(), 1):
        where = f'{T701}:{number}'
        if line.startswith('## ') or line.startswith('### '):
            reading = next((r for r in ('ZL3b', 'IT2a') if r in line), None)
            continue
        if line.startswith('Planted ratio'):
            check(f'{where} planted ratio', re.search(r'ratio (\d\.\d+)', line)[1], f"{MINE['ratio']:.4f}")
            continue
        if line.startswith('ZL3b verdict') or line.startswith('### '):
            continue
        if not line.startswith('|') or line.startswith('|---') or reading is None:
            continue
        cells = [c.strip() for c in line.strip('|').split(' | ')]
        if cells[0] in ('Group', 'Hand'):
            table = {12: 'gate', 2: 'verdict', 7: 'observed', 8: 'pairs'}.get(len(cells))
            if cells[0] == 'Group' and len(cells) == 11:
                table = 'gate'
            continue
        # group labels contain "|", so split again from the raw line
        match = re.match(r'\| (\S+?\|\S+?) \| (.*) \|$', line)
        if table == 'verdict':
            check(f'{where} {reading} hand {cells[0]} verdict', cells[1], MINE[reading]['verdicts'].get(cells[0]))
            continue
        label, cells = match[1], match[2].split(' | ')
        g = MINE[reading]['groups'][label]
        name = f'{where} {reading} {label}'
        if table == 'gate':
            kind, paragraphs, lines, exact, planted, cut, completed, detected, false, gate = cells
            check(f'{name} kind', kind, g['kind'])
            check(f'{name} paragraphs', int(paragraphs), g['paragraphs'])
            check(f'{name} lines', int(lines), g['lines'])
            if exact == '-':
                check(f'{name} gate', gate, 'under 30 paragraphs' if g['paragraphs'] < 30 else 'gated')
                continue
            check(f'{name} exact E', exact, f"{g['exact']:.1f}")
            check(f'{name} planted', int(planted), g['planted'])
            check(f'{name} cut', int(cut), g['cut'], 3 * g['cut_se'])
            check(f'{name} completed', int(completed), g['completed'], binomial(g['completed_q']))
            check(f'{name} detected', int(detected), g['detected'], binomial(g['detected_q']))
            check(f'{name} false', int(false), g['false'], binomial(g['false_f']))
            check(f'{name} gate', gate, 'testable' if g['testable'] else 'untestable')
        elif table == 'observed':
            kind, testable, observed, exact, ratio, p = cells
            check(f'{name} observed-table kind', kind, g['kind'])
            check(f'{name} testable', testable, 'yes' if g['testable'] else 'no')
            check(f'{name} O', int(observed), g['observed'])
            check(f'{name} E', exact, f"{g['exact']:.1f}")
            check(f'{name} O/E', ratio, f"{g['ratio']:.3f}")
            check(f'{name} p', p, f"{g['p']:.4f}", p_tolerance(g['p']))
        elif table == 'pairs':
            pairs = ('y>o', 'y>d', 'o>q', 'd>q', 's>q', 'q>ch', 'q>sh')
            for pair, cell, o, e in zip(pairs, cells, g['observed_pairs'], g['exact_pairs'], strict=True):
                check(f'{name} {pair} O/E cell', cell, f'{o}/{e:.1f} = {o / e:.2f}')


def quoted():
    zl, it = MINE['ZL3b']['groups'], MINE['IT2a']['groups']
    f780 = next(f'findings.csv:{n}' for n, line in enumerate((ROOT / 'findings.csv').read_text().splitlines(), 1)
                if line.startswith('F780,'))
    hands = ('1|H', '1|P', '2|B', '2|H')
    for label, ratio in zip(hands, ('1.37', '1.42', '1.50', '1.41')):
        check(f'{f780} {label} O/E', ratio, f"{zl[label]['ratio']:.2f}")
    for label, o, e in (('1|H', 239, '174.4'), ('1|P', 38, '26.8'), ('2|B', 158, '105.2'), ('2|H', 31, '22.0'),
                        ('3|S', 116, '99.3')):
        check(f'{f780} {label} O', o, zl[label]['observed'])
        check(f'{f780} {label} E', e, f"{zl[label]['exact']:.1f}")
    low, high = (f(zl[h]['p'] for h in hands) for f in (min, max))
    check(f'{f780} lowest p of hands 1-2', '.0001', f'{low:.4f}', p_tolerance(low))
    check(f'{f780} highest p of hands 1-2', '.0006', f'{high:.4f}', p_tolerance(high))
    check(f'{f780} 3|S O/E', '1.17', f"{zl['3|S']['ratio']:.2f}")
    check(f'{f780} 3|S p', '.0002', f"{zl['3|S']['p']:.4f}", p_tolerance(zl['3|S']['p']))
    check(f'{f780} pooled herbal B O/E', '1.45', f"{zl['2+3|H-B']['ratio']:.2f}")
    check(f'{f780} planted ratio', '1.37', f"{MINE['ratio']:.2f}")
    check(f'{f780} hand 3 gated groups', '3|S', ' '.join(k for k, g in zl.items() if k.startswith('3|') and 'exact' in g))
    for label in ('1|H', '1|P', '2|B', '2|H', '3|S'):
        check(f'{f780} {label} detected of 20', 20, zl[label]['detected'], binomial(zl[label]['detected_q']))
    check(f'{f780} 1|P false calls', 1, zl['1|P']['false'], binomial(zl['1|P']['false_f']))
    check(f'{f780} IT2a verdicts agree', 'yes', 'yes' if MINE['IT2a']['verdicts'] == MINE['ZL3b']['verdicts'] else 'no')

    plan = 'results/t701/plan.md:12'
    check(f'{plan} pooled observed', 647, MINE['ZL3b']['all']['observed'])
    check(f'{plan} pooled expected', '472.21', f"{MINE['ZL3b']['all']['exact']:.2f}")
    stored = json.loads((ROOT / 'results/t668/score_ZL3b.json').read_text())['groups']
    for hand in ('1', '2', '3', '5'):
        g = stored[hand]
        check(f'{T701}:138 hand {hand} sections add to T668 (paragraphs, lines, total)',
              f"{g['paragraphs']} {g['lines']} {g['total']}", ' '.join(map(str, MINE['ZL3b']['hand_sums'][hand])))
    ratios = [g['ratio'] for g in zl.values() if g['kind'] == 'hand' and 'exact' in g]
    check(f'{T701}:137 lowest hand-group O/E', '1.17', f'{min(ratios):.2f}')
    check(f'{T701}:137 highest hand-group O/E', '1.50', f'{max(ratios):.2f}')
    for name, groups in (('ZL3b', zl), ('IT2a', it)):
        check(f'{T701}:139 {name} 1|P unplanted p<.01 of 20', 1, groups['1|P']['false'], binomial(groups['1|P']['false_f']))
    check(f'{T701}:139 IT2a *|H unplanted p<.01 of 20', 1, it['*|H']['false'], binomial(it['*|H']['false_f']))

    fewest = min((k for k, g in zl.items() if g['kind'] == 'hand' and 'exact' in g), key=lambda k: zl[k]['lines'])
    check(f'{T701}:135 (notes.md:5) text: gated hand group with the fewest lines', '2|H', fewest)
    check(f'{T701}:139 (notes.md:9) text: chance of 1 in 20 at p<.01', '0.02',
          f'{20 * .01 * .99 ** 19:.3f}', None, False)


table_checks()
quoted()
with open(sys.argv[1], 'w', newline='') as handle:
    writer = csv.writer(handle, lineterminator='\n')
    writer.writerow(('name', 'T701', 'recount', 'tolerance', 'pass'))
    writer.writerows(rows)
failed = [r for r in rows if r[4] == 'no']
print(len(rows), 'values,', len(rows) - len(failed), 'pass,', len(failed), 'fail')
for r in failed:
    print(*r, sep='; ')
