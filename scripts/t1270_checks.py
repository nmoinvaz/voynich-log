"""Compare T759's report and F851 with the recount. Usage: t1270_checks.py counts.json checks.csv"""
import csv
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UNITS = {'Last words, first glyphs (primary)': 'primary', 'Last glyphs of the last words (beside)': 'lastglyph',
         'Ends within one word in length (beside)': 'near', 'The rest (beside)': 'far'}
PAIR_NAMES = ['y>o', 'y>d', 'o>q', 'd>q', 's>q', 'q>C', 'q>H']

got = json.loads(Path(sys.argv[1]).read_text())
rows = []


def add(name, theirs, mine, tolerance, deciding, ok):
    rows.append((name, theirs, mine, tolerance, 'yes' if deciding else 'no', 'pass' if ok else 'FAIL'))


def digits(text):
    return len(text.split('.')[1]) if '.' in text else 0


def exact(name, theirs, value, deciding=False):
    mine = format(value, f'.{digits(theirs)}f')
    add(name, theirs, mine, 'exact', deciding, float(mine) == float(theirs))


def near(name, theirs, centre, se, deciding=False, half=None):
    d = digits(theirs)
    if half is None:
        half = 0.5 * 10 ** -d if d else 0
    tol = 3 * se + half
    add(name, theirs, f'{centre:.{d + 2}f}', f'{tol:.{d + 3}f}', deciding, abs(float(theirs) - centre) <= tol + 1e-12)


def truth(name, claim, holds, deciding=False):
    add(name, claim, claim if holds else 'not so', 'exact', deciding, holds)


def of20(name, theirs, rate, deciding=False):
    near(name, theirs, 20 * rate, math.sqrt(20 * rate * (1 - rate)), deciding, half=0)


def score(src, reading, unit, field, theirs, deciding=None):
    s = got[reading][unit]
    if deciding is None:
        deciding = (unit == 'primary' or (unit == 'near' and field in ('pairs', 'o', 'e', 'oe', 'p')))
    name = f'{src} {reading} {unit} {field}'
    if field in ('pairs', 'pages', 'o', 'e', 'oe'):
        exact(name, theirs, s[field], deciding)
    elif field == 'p':
        near(name, theirs, s['p'], s['p_se'], deciding)
    else:
        b = s['interval'][field]
        near(name, theirs, b['centre'], b['se'], deciding)


def report():
    reading = section = header = None
    for number, line in enumerate((ROOT / 'results/t759/t759.md').read_text().splitlines(), 1):
        src = f't759.md:{number}'
        m = re.match(r'## (\w+): observed \(verdict \*\*(.*)\*\*\)', line)
        if m:
            reading, header = m.group(1), None
            truth(f'{src} {reading} verdict', m.group(2), call(reading) == m.group(2), True)
            continue
        if line.startswith('#'):
            section, header = line, None
            continue
        m = re.match(r'ZL3b verdict.*?\. (\d+) of the seven pairs in (\d+) line pairs against ([\d.]+) expected '
                     r'\(O/E ([\d.]+), interval ([\d.]+) to ([\d.]+), p ([\d.]+)\)', line)
        if m:
            for field, v in zip(('o', 'pairs', 'e', 'oe', 'low', 'high', 'p'), m.groups()):
                score(src, 'ZL3b', 'primary', field, v)
        if not line.startswith('|') or line.startswith('|-'):
            continue
        cells = [c.strip() for c in line.strip('|').split('|')]
        if header is None:
            header = cells
            continue
        if 'Power gate' in section:
            r, pairs, pages, e, sd, cut, prob, completed, detected, false, state = cells
            g = got[r]['gate']
            exact(f'{src} {r} gate pairs', pairs, g['pairs'], True)
            exact(f'{src} {r} gate pages', pages, g['pages'])
            exact(f'{src} {r} gate exact E', e, g['e'], True)
            near(f'{src} {r} gate null sd', sd, g['null_sd'], g['null_sd_se'])
            near(f'{src} {r} gate cut', cut, g['cut'], g['cut_se'])
            exact(f'{src} {r} gate plant probability', prob, g['probability'])
            of20(f'{src} {r} gate completed', completed, g['completed_rate'])
            of20(f'{src} {r} gate detected', detected, g['detect_rate'], True)
            of20(f'{src} {r} gate false', false, g['false_rate'])
            truth(f'{src} {r} gate state', state, (20 * g['detect_rate'] >= 16) == (state == 'testable'), True)
        elif header[:2] == ['Units', 'Pairs']:
            unit = UNITS[cells[0]]
            for field, v in zip(('pairs', 'pages', 'o', 'e', 'oe'), cells[1:6]):
                score(src, reading, unit, field, v)
            for field, v in zip(('low', 'high'), cells[6].split(' to ')):
                score(src, reading, unit, field, v)
            score(src, reading, unit, 'p', cells[7])
        elif 'per pair' in section:
            unit = UNITS[cells[0]]
            for pair, cell in zip(PAIR_NAMES, cells[1:]):
                o, e = got[reading][unit]['pair'][pair]
                name = f'{src} {reading} {unit} {pair}'
                m = re.match(r'(\d+)/([\d.]+) = ([\d.]+)$', cell)
                if m:
                    exact(name + ' O', m.group(1), o)
                    exact(name + ' E', m.group(2), e)
                    exact(name + ' O/E', m.group(3), o / e)
                else:
                    truth(name, cell, cell == f'{o}/0' and e == 0)
        elif header[0] == 'Class':
            for unit, cell in zip((UNITS[h] for h in header[1:]), cells[1:]):
                o, e = got[reading][unit]['same'][cells[0]]
                a, b = cell.split(' / ')
                exact(f'{src} {reading} {unit} same {cells[0]} O', a, o)
                exact(f'{src} {reading} {unit} same {cells[0]} E', b, e)
        elif header[1] == 'Same-class O':
            unit = UNITS[cells[0]]
            o, e = got[reading][unit]['same_total']
            exact(f'{src} {reading} {unit} same total O', cells[1], o)
            exact(f'{src} {reading} {unit} same total E', cells[2], e)
            exact(f'{src} {reading} {unit} same total O/E', cells[3], o / e)


def call(reading):
    s, g = got[reading]['primary'], got[reading]['gate']
    if 20 * g['detect_rate'] < 16:
        return 'untestable'
    if s['p'] < .05 and s['oe'] > 1:
        return 'pair'
    if s['p'] >= .05 and s['interval']['high']['centre'] < 1.2:
        return 'do not pair'
    return 'mixed'


def quoted():
    """Numbers in README.md and F851, each with the file line it is quoted from."""
    def many(src, reading, unit, **fields):
        for field, v in fields.items():
            score(src, reading, unit, {'lo': 'low', 'hi': 'high'}.get(field, field), v)

    for src in ('README.md:7', 'F851'):
        many(src, 'ZL3b', 'primary', o='225', e='220.3', oe='1.02', lo='0.93', hi='1.12')
    many('README.md:7', 'ZL3b', 'primary', pairs='3311', p='.354')
    many('F851', 'ZL3b', 'primary', p='.35')
    many('README.md:7', 'IT2a', 'primary', o='222', e='208.1', oe='1.07', lo='0.97', hi='1.17', p='.118')
    many('F851', 'IT2a', 'primary', oe='1.07')
    for r, detected, false in (('ZL3b', '20', '1'), ('IT2a', '20', '0')):
        g = got[r]['gate']
        of20(f'README.md:7 {r} detected', detected, g['detect_rate'], True)
        of20(f'README.md:7 {r} false', false, g['false_rate'])
        of20(f'F851 {r} detected', detected, g['detect_rate'], True)
    for src in ('README.md:15', 'README.md:16'):
        r, unit = 'ZL3b', 'primary'
    many('README.md:15', r, unit, oe='1.02', lo='0.93', hi='1.12', p='.354')
    many('README.md:15', 'IT2a', unit, oe='1.07', lo='0.97', hi='1.17', p='.118')
    many('README.md:16', 'ZL3b', 'lastglyph', oe='1.07', lo='0.85', hi='1.29', p='.309')
    many('README.md:16', 'IT2a', 'lastglyph', oe='1.06', lo='0.85', hi='1.27', p='.335')
    many('README.md:17', 'ZL3b', 'near', oe='1.17', lo='1.04', hi='1.30', p='.005')
    many('README.md:17', 'IT2a', 'near', oe='1.17', lo='1.03', hi='1.31', p='.007')
    many('README.md:18', 'ZL3b', 'far', oe='0.83', lo='0.69', hi='0.98', p='.988')
    many('README.md:18', 'IT2a', 'far', oe='0.87', lo='0.71', hi='1.04', p='.951')
    many('F851', 'ZL3b', 'near', oe='1.17', p='.005')
    many('F851', 'IT2a', 'near', oe='1.17', p='.007')
    many('F851', 'ZL3b', 'far', oe='.83')
    many('F851', 'IT2a', 'far', oe='.87')
    z = got['ZL3b']
    exact('README.md:21 ZL3b same O', '670', z['primary']['same_total'][0])
    exact('README.md:21 ZL3b same E', '742.2', z['primary']['same_total'][1])
    for unit, v, line in (('primary', '0.90', 21), ('near', '0.84', 21), ('far', '1.00', 21)):
        o, e = z[unit]['same_total']
        exact(f'README.md:{line} ZL3b {unit} same O/E', v, o / e)
    for r in ('ZL3b', 'IT2a'):
        e = {k: v[1] for k, v in got[r]['lastglyph']['pair'].items()}
        truth(f'README.md:22 {r} only y>o y>d have expectation', 'so', [k for k in e if e[k]] == ['y>o', 'y>d'])
        truth(f'README.md:20 {r} near interval above 1', 'so', got[r]['near']['interval']['low']['centre'] > 1)
        truth(f'README.md:20 {r} rest below expectation', 'so', got[r]['far']['o'] < got[r]['far']['e'])


report()
quoted()
with open(sys.argv[2], 'w', newline='') as f:
    w = csv.writer(f, lineterminator='\n')
    w.writerow(['name', 't759', 'recount', 'tolerance', 'deciding', 'pass'])
    w.writerows(rows)
decide = [r for r in rows if r[4] == 'yes']
print(f'rows {len(rows)}, deciding {len(decide)}, failing {sum(r[5] == "FAIL" for r in rows)}, '
      f'deciding failing {sum(r[5] == "FAIL" for r in decide)}')
for r in rows:
    if r[5] == 'FAIL':
        print(*r, sep=' | ')
