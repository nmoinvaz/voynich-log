"""T1462: compare the reports' numbers with a recount. Usage: t1462_compare.py REPO OWN.json OUT.csv
[BESIDE.json] [e=N] [a=N] [cp=N] [cr=N]"""
import csv, json, math, re, sys
from pathlib import Path

repo, own_path, out_path = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
own = json.loads(own_path.read_text())
rest = [a for a in sys.argv[4:] if '=' not in a]
beside = json.loads(Path(rest[0]).read_text()) if rest else None
N = dict(e=1000, a=1000, cr=10)
N.update({k: int(v) for k, v in (a.split('=') for a in sys.argv[4:] if '=' in a)})
rows = []
RE_E, RE_A = 'results/t418e/t418e.md', 'results/t422a/t422a.md'


def half_digit(s):
    return 0.5 * 10 ** -(len(s.split('.')[1]) if '.' in s else 0)


def add(name, where, target, value, se, deciding, n_own, n_tgt, alt=None, shown=None):
    """se None means exact."""
    t = float(target.replace(',', '').replace('+', ''))
    if se is None:
        tol = 0.0
        ok = value == t
    else:
        tol = 4 * se * math.sqrt(1 + n_own / n_tgt) + half_digit(target)
        ok = abs(value - t) <= tol + 1e-12
    rows.append([name, where, target, shown or f'{value:.6g}', '' if alt is None else f'{alt:.6g}',
                 'exact' if se is None else f'{tol:.6g}', 'yes' if deciding else 'no', 'pass' if ok else 'FAIL'])


def lines(f):
    return list(enumerate((repo / f).read_text().splitlines(), 1))


def cells(line):
    return [c.strip() for c in line.strip('|').split('|')]


TEXT = {'Latin in': 'Latin', 'German in': 'German', 'Latin, 2%': 'plant', 'Voynich ZL': 'ZL', 'Voynich IT2a': 'IT2a'}
for i, l in lines(RE_E):
    if not l.startswith('| ') or l.startswith('| Text'):
        continue
    c = cells(l)
    t = next(v for k, v in TEXT.items() if c[0].startswith(k))
    key = f'e|{t}|{c[1]}|{c[3]}'
    ne = own['config']['perms']
    for name, field, col, dec in (('pairs', 'pairs', 2, True), ('last O/E', 'oe', 4, True), ('last z', 'z', 5, True),
                                  ('length O/E', 'loe', 6, False), ('length z', 'lz', 7, False)):
        add(f'{key} {name}', f'{RE_E}:{i}', c[col], own[key][field], None if field == 'pairs' else own[key]['se_' + field],
            dec, ne, N['e'], beside and beside[key][field])

kind = {'negative': 'negative', 'glance plant': 'glance', 'line-mix plant': 'mix'}
for i, l in lines(RE_A):
    if not l.startswith('| '):
        continue
    c = cells(l)
    if c[0] in ('A', 'B'):
        key = f'c|{kind[c[1]]}|{c[0]}'
        o = own[key]
        nr = own['config']['ctl_runs']
        for name, field, col, dec in (('q', 'q', 2, False), ('O/E_0-1', 'oe0', 3, True), ('peak', 'peak', 4, True)):
            se = o['se_' + field]
            add(f'{key} {name}', f'{RE_A}:{i}', c[col], o[field], se, dec, nr, N['cr'], beside and beside[key][field])
        k, t = o['positive'], int(c[5].split('/')[0])
        p = (k + t + 1) / 22 if k in (0, nr) or t in (0, 10) else k / nr
        se = 10 * math.sqrt(p * (1 - p) / 10)
        add(f'{key} positive of 10', f'{RE_A}:{i}', str(t), k, se, True, nr, N['cr'], beside and beside[key]['positive'])
    elif c[0].startswith('Voynich '):
        t = c[0].split()[1]
        h = {'all': 'all', 'quire half 1': 'h1', 'quire half 2': 'h2'}[c[3]]
        key = f'a|{t}|{c[1]}|{h}'
        o = own[key]
        na = own['config']['perms']

        def put(name, field, text, dec, exact=False):
            add(f'{key} {name}', f'{RE_A}:{i}', text, o[field], None if exact else o['se_' + field], dec, na, N['a'],
                beside and beside[key][field])

        put('pairs', 'n', c[2], True, True)
        put('n F1', 'n', c[4], True, True)
        for d, col in zip((-3, -2, 0, 2, 3), range(5, 10)):
            put(f'O/E d={d}', f'oe{d}', c[col], False)
        put('peak', 'peak', c[10], True)
        put('z peak', 'zpeak', c[11], True)
        m = re.match(r'(\S+) \((\S+)\)', c[12])
        put('T418e-filter O/E_0', 'eoe', m[1], False)
        put('T418e-filter z', 'ez', m[2], False)
        m = re.match(r'(\d+), (\S+), (\S+) \((\S+)\)', c[13])
        put('same-first n', 'sn', m[1], False, True)
        put('same-first O/E_0', 'soe', m[2], False)
        put('same-first peak', 'speak', m[3], False)
        put('same-first z', 'szpeak', m[4], False)
        m = re.match(r'(\S+) \((\S+)\)', c[14])
        put('dLOR', 'dlor', m[1], False)
        put('dLOR z', 'zlor', m[2], False)


def calls(o):
    out = {}
    bib = all(not (o[f'e|{t}|{l}|above']['oe'] >= 1.05 and o[f'e|{t}|{l}|above']['z'] >= 3)
              for l in 'AB' for t in ('Latin', 'German'))
    plant = all(o[f'e|plant|{l}|above']['z'] >= 3 for l in 'AB')
    out['T418e controls'] = 'pass' if bib and plant else 'FAIL'
    for l in 'AB':
        a = [o[f'e|{t}|{l}|above'] for t in ('ZL', 'IT2a')]
        refs = [o[f'e|{t}|{l}|{r}']['oe'] for t in ('ZL', 'IT2a') for r in ('two_up', 'other')]
        rule = ('supported' if all(x['oe'] >= 1.05 and x['z'] >= 3 for x in a) and
                all(o[f'e|{t}|{l}|above']['oe'] > o[f'e|{t}|{l}|{r}']['oe'] for t in ('ZL', 'IT2a')
                    for r in ('two_up', 'other')) else
                'refuted' if all(x['z'] < 2 for x in a) else 'undecided')
        out[f'T418e {l} call'] = out['T418e controls'] == 'pass' and rule or 'control-failed'
        good = (o[f'c|negative|{l}']['positive'] <= 1 and o[f'c|glance|{l}']['positive'] >= 8 and
                o[f'c|mix|{l}']['positive'] <= 1)
        v = [o[f'a|{t}|{l}|all'] for t in ('ZL', 'IT2a')]
        rule = ('supported' if all(x['peak'] >= 0.025 and x['zpeak'] >= 3 for x in v) and
                all(o[f'a|{t}|{l}|{h}']['peak'] > 0 for t in ('ZL', 'IT2a') for h in ('h1', 'h2')) else
                'refuted' if all(x['zpeak'] < 2 for x in v) else 'undecided')
        out[f'T422a {l} controls'] = 'pass' if good else 'FAIL'
        out[f'T422a {l} call'] = rule if good else 'control-failed'
    return out


want = {'T418e controls': ('FAIL', f'{RE_E}:28'), 'T418e A call': ('control-failed', f'{RE_E}:29'),
        'T418e B call': ('control-failed', f'{RE_E}:30'), 'T422a A controls': ('FAIL', f'{RE_A}:18'),
        'T422a B controls': ('FAIL', f'{RE_A}:18'), 'T422a A call': ('control-failed', f'{RE_A}:38'),
        'T422a B call': ('control-failed', f'{RE_A}:39')}
got, alt = calls(own), beside and calls(beside)
for k, (t, where) in want.items():
    for i, l in lines(where.split(':')[0]):
        if k.startswith('T422a') and ((k.endswith('controls') and l.startswith('Controls:')) or
                                      (k.endswith('call') and l.startswith(f'- {k.split()[1]}: peak'))):
            where = f'{RE_A}:{i}'
        if k.startswith('T418e') and ((k.endswith('controls') and l.startswith('Controls:')) or
                                      (k.endswith('call') and l.startswith(f'- {k.split()[1]}: above'))):
            where = f'{RE_E}:{i}'
    rows.append([k, where, t, got[k], alt[k] if alt else '', 'exact', 'yes', 'pass' if got[k] == t else 'FAIL'])

w = csv.writer(out_path.open('w', newline=''), lineterminator='\n')
w.writerow(['name', 'file:line', 'T418', 'recount', 'committed_loader', 'tolerance', 'deciding', 'pass'])
w.writerows(rows)
fails = [r for r in rows if r[-1] == 'FAIL']
print(len(rows), 'rows;', sum(r[-2] == 'yes' for r in rows), 'deciding;', len(fails), 'fail;',
      sum(r[-2] == 'yes' for r in fails), 'deciding fail')
