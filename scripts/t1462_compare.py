"""T1462: compare the reports' numbers with a recount. Usage: t1462_compare.py REPO OWN.json OUT.csv
[e=N] [a=N] [cr=N]"""
import csv, json, math, re, sys
from pathlib import Path

repo, own_path, out_path = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
own = json.loads(own_path.read_text())
N = dict(e=1000, a=400, cr=10)
N.update({k: int(v) for k, v in (a.split('=') for a in sys.argv[4:] if '=' in a)})
rows = []
RE_E, RE_A = 'results/t418e/t418e.md', 'results/t422a/t422a.md'


def rounded(x, s):
    return float(f'{x:.{len(s.split(".")[1]) if "." in s else 0}f}')


def half_digit(s):
    return 0.5 * 10 ** -(len(s.split('.')[1]) if '.' in s else 0)


def add(name, where, target, value, se, deciding, n_own, n_tgt, shown=None):
    """se None means exact."""
    t = float(target.replace(',', '').replace('+', ''))
    if se is None:
        tol = 0.0
        ok = value == t
    else:
        tol = 4 * se * math.sqrt(1 + n_own / n_tgt) + half_digit(target)
        ok = abs(value - t) <= tol + 1e-12
    rows.append([name, where, target, shown or f'{value:.6g}', 'exact' if se is None else f'{tol:.6g}', 'yes' if deciding else 'no', 'pass' if ok else 'FAIL'])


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
        se = own[key].get('se_' + field)
        if field == 'pairs':
            se = None
        if own['config'].get('replay'):
            se = None
        add(f'{key} {name}', f'{RE_E}:{i}', c[col], rounded(own[key][field], c[col]) if own['config'].get('replay')
            else own[key][field], se, dec, ne, N['e'], f'{own[key][field]:.6g}')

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
            if own['config'].get('replay'):
                add(f'{key} {name}', f'{RE_A}:{i}', c[col], rounded(o[field], c[col]), None, dec, nr, N['cr'],
                    f'{o[field]:.6g}')
            else:
                add(f'{key} {name}', f'{RE_A}:{i}', c[col], o[field], se, dec, nr, N['cr'])
        k, t = o['positive'], int(c[5].split('/')[0])
        p = (k + t + 1) / 22 if k in (0, nr) or t in (0, 10) else k / nr
        se = 10 * math.sqrt(p * (1 - p) / 10)
        if own['config'].get('replay'):
            se = None
        add(f'{key} positive of 10', f'{RE_A}:{i}', str(t), k, se, True, nr, N['cr'])
    elif c[0].startswith('Voynich '):
        t = c[0].split()[1]
        h = {'all': 'all', 'quire half 1': 'h1', 'quire half 2': 'h2'}[c[3]]
        key = f'a|{t}|{c[1]}|{h}'
        o = own[key]
        na = own['config'].get('perms_a', own['config']['perms'])

        def put(name, field, text, dec, exact=False):
            rp = own['config'].get('replay')
            add(f'{key} {name}', f'{RE_A}:{i}', text, rounded(o[field], text) if rp else o[field],
                None if exact or rp else o['se_' + field], dec, na, N['a'],
                f'{o[field]:.6g}')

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
got = calls(own)
for k, (t, where) in want.items():
    for i, l in lines(where.split(':')[0]):
        if k.startswith('T422a') and ((k.endswith('controls') and l.startswith('Controls:')) or
                                      (k.endswith('call') and l.startswith(f'- {k.split()[1]}: peak'))):
            where = f'{RE_A}:{i}'
        if k.startswith('T418e') and ((k.endswith('controls') and l.startswith('Controls:')) or
                                      (k.endswith('call') and l.startswith(f'- {k.split()[1]}: above'))):
            where = f'{RE_E}:{i}'
    rows.append([k, where, t, got[k], 'exact', 'yes', 'pass' if got[k] == t else 'FAIL'])

if 'n|full' in own:
    def v(t, l, h, f):
        return own[f'a|{t}|{l}|{h}'][f]

    def note(name, where, text, value, se=0.0):
        add(name, where, text, value, se, False, 1, 1)

    def line_of(f, needle):
        return next(f'{f}:{i}' for i, l in lines(f) if needle in l)

    at = line_of(RE_A, "A's negative runs averaged")
    note('note A negative mean O/E_0', at, '1.026', 1 + own['c|negative|A']['oe0'], own['c|negative|A']['se_oe0'])
    note('note A negative runs at 1.00 or above', at, '10', own['c|negative|A']['at_least_one'], 1.0)
    for name, key, text in (('ten more', 'full', '.995'), ('page-only strata', 'page', '.999'),
                            ('page x parity strata', 'page_parity', '.998')):
        note(f'note {name} O/E_0', at, text, own[f'n|{key}']['oe'], own[f'n|{key}']['se_oe'])
    note('note ten more SD', at, '.032', own['n|full']['sd'], own['n|full']['sd'] / math.sqrt(18))
    at = line_of(RE_A, '- Power:')
    note('note B peak SD (ZL peak / z)', at, '.014', v('ZL', 'B', 'all', 'peak') / v('ZL', 'B', 'all', 'zpeak'))
    at = line_of(RE_A, '- Exploratory reading, B')
    for t, m in (('ZL', '1.009'), ('IT2a', '1.008')):
        d = [v(t, 'B', 'all', f'oe{k}') for k in (-3, -2, 2, 3)]
        se = math.sqrt(sum(v(t, 'B', 'all', f'se_oe{k}') ** 2 for k in (-3, -2, 2, 3))) / 4
        note(f'note B {t} mean O/E at offsets', at, m, sum(d) / 4, se)
    at = line_of(RE_A, '- Exploratory, separate')
    for t, n, o, dl, z in (('ZL', '1783', '1.00', '-.07', '-1.2'), ('IT2a', '1844', '1.02', '-.04', '-.6')):
        note(f'note B {t} same-first n', at, n, v(t, 'B', 'all', 'sn'), None)
        note(f'note B {t} same-first O/E', at, o, v(t, 'B', 'all', 'soe'), v(t, 'B', 'all', 'se_soe'))
        note(f'note B {t} dLOR', at, dl, v(t, 'B', 'all', 'dlor'), v(t, 'B', 'all', 'se_dlor'))
        note(f'note B {t} dLOR z', at, z, v(t, 'B', 'all', 'zlor'), v(t, 'B', 'all', 'se_zlor'))
    # findings rows restate the tables
    f453 = next(f'findings.csv:{i}' for i, l in lines('findings.csv') if l.startswith('F453,'))
    f479 = next(f'findings.csv:{i}' for i, l in lines('findings.csv') if l.startswith('F479,'))
    for t, oe, z, oea, za in (('ZL', '1.055', '4.6', '1.05', '2.0'), ('IT2a', '1.045', '3.7', '1.06', '2.2')):
        for l, o, s in (('B', oe, z), ('A', oea, za)):
            r = own[f'e|{t}|{l}|above']
            note(f'F453 {l} {t} O/E', f453, o, r['oe'], r['se_oe'])
            note(f'F453 {l} {t} z', f453, s, r['z'], r['se_z'])
        r = own[f'e|{t}|B|two_up']
        note(f'F453 B {t} two up', f453, '1.02', r['oe'], r['se_oe'])
        r = own[f'e|{t}|B|other']
        rows.append([f'F453 B {t} elsewhere in 1.00-1.01', f453, '1.00-1.01', f"{r['oe']:.6g}",
                     f"0.005 + {4 * r['se_oe'] * math.sqrt(2):.6g}", 'no',
                     'pass' if 0.995 - 4 * r['se_oe'] * 2 ** .5 <= r['oe'] <= 1.015 + 4 * r['se_oe'] * 2 ** .5 else 'FAIL'])
    for t, oe, off, pk, z, za, filt in (('ZL', '1.051', '1.009', '.042', '2.9', '1.1', '1.055'),
                                        ('IT2a', '1.043', '1.008', '.035', '2.5', '1.4', '1.045')):
        note(f'F479 B {t} O/E', f479, oe, v(t, 'B', 'all', 'oe0'), v(t, 'B', 'all', 'se_oe0'))
        note(f'F479 B {t} peak', f479, pk, v(t, 'B', 'all', 'peak'), v(t, 'B', 'all', 'se_peak'))
        note(f'F479 B {t} z', f479, z, v(t, 'B', 'all', 'zpeak'), v(t, 'B', 'all', 'se_zpeak'))
        note(f'F479 A {t} peak z', f479, za, v(t, 'A', 'all', 'zpeak'), v(t, 'A', 'all', 'se_zpeak'))
        note(f'F479 B {t} T418e filter', f479, filt, v(t, 'B', 'all', 'eoe'), v(t, 'B', 'all', 'se_eoe'))
    rows.append(['F479 B pairs about 9700', f479, '9700', f"{v('ZL', 'B', 'all', 'n')}", '50', 'no',
                 'pass' if abs(v('ZL', 'B', 'all', 'n') - 9700) <= 50 else 'FAIL'])

w = csv.writer(out_path.open('w', newline=''), lineterminator='\n')
w.writerow(['name', 'file:line', 'T418', 'recount', 'tolerance', 'deciding', 'pass'])
w.writerows(rows)
fails = [r for r in rows if r[-1] == 'FAIL']
print(len(rows), 'rows;', sum(r[-2] == 'yes' for r in rows), 'deciding;', len(fails), 'fail;',
      sum(r[-2] == 'yes' for r in fails), 'deciding fail')
