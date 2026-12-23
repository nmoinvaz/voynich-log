"""Usage: t1328_check.py results/t770 recount.json checks.csv"""
import csv, json, re, sys

md = open(sys.argv[1] + '/t770.md', encoding='utf-8').read()
readme = open(sys.argv[1] + '/README.md', encoding='utf-8').read()
R = json.load(open(sys.argv[2]))
rows = []

def digits(s):
    return len(s.split('.')[1]) if '.' in s else 0

def exact(name, t, own, dec):
    d = digits(t)
    ok = f'{own:.{d}f}' == f'{float(t):.{d}f}'
    rows.append([name, t, f'{own:.{max(d, 0) + (2 if d else 0)}f}', 'exact', int(dec), 'pass' if ok else 'FAIL', '', ''])

def drawn(name, t, own, se_t, se_o, dec, half=None):
    if half is None:
        half = 0.5 * 10 ** -digits(t)
    diff = abs(float(t) - own)
    tol = 4 * (se_t ** 2 + se_o ** 2) ** .5 + half
    tol3 = 3 * se_o + half
    rows.append([name, t, f'{own:.5f}', f'{tol:.5f}', int(dec),
                 'pass' if diff <= tol + 1e-12 else 'FAIL', f'{tol3:.5f}',
                 'pass' if diff <= tol3 + 1e-12 else 'FAIL'])

def table(after, text=md):
    part = text.split(after, 1)[1]
    lines, on = [], False
    for l in part.split('\n'):
        if l.startswith('|'):
            on = True
            lines.append([c.strip() for c in l.strip('|').split('|')])
        elif on:
            break
    return lines[2:]

def interval(name, s, x, dec):
    lo, hi = s.split(' to ')
    drawn(name + '.lo', lo, x['lo'], x['lo_se'], x['lo_se'], dec)
    drawn(name + '.hi', hi, x['hi'], x['hi_se'], x['hi_se'], dec)

def pval(name, t, x, dec):
    q = x['p_exact'] if x['p_exact'] is not None else x['p']
    se = (max(0.0, q * (1 - q)) / 10000) ** .5
    drawn(name + '.p', t, x['p'], se, se, dec)

def stat(name, x, units, O, E, OE, ci, p, dec):
    if units is not None:
        exact(name + '.units', units, x['units'], dec)
    exact(name + '.O', O, x['O'], dec)
    exact(name + '.E', E, x['E'], dec)
    exact(name + '.OE', OE, x['OE'], dec)
    interval(name, ci, x, dec)
    pval(name, p, x, dec)

def ex(s):
    return 'page' if s == 'page' else 'class'

for r in table('## Units'):
    keys = ['pairs', 'no_pair', 'no_second', 'lower_q', 'units', 'pages', 'stem', 'third']
    for k, t in zip(keys, r[1:]):
        exact(f'units.{r[0]}.{k}', t, R[r[0]]['counts'][k], k != 'stem' and k != 'third')
for r in table('## Control'):
    stat(f'control.{r[0]}.{ex(r[2])}', R[r[0]]['u1']['AB|' + ex(r[2])], *[r[1]] + r[3:], True)
for title, w in (('## The second word above', 'u2'), ('## The third word above', 'u3')):
    for r in table(title):
        g = 'AB' if r[1] == 'A and B' else r[1]
        stat(f'{w}.{r[0]}.{g}.{ex(r[3])}', R[r[0]][w][f'{g}|{ex(r[3])}'], r[2], *r[4:],
             w == 'u2' and g == 'AB')
for r in table('## Power gate'):
    n = r[0]
    g = R[n]['gate']
    exact(f'gate.{n}.units', r[1], g['units'], False)
    exact(f'gate.{n}.E', r[2], g['E'], False)
    drawn(f'gate.{n}.sd', r[3], g['sd'], g['sd'] / 20000 ** .5, 0, False)
    drawn(f'gate.{n}.cut', r[4], g['cut'], (.05 * .95 / 10000) ** .5 / g['cut_pmf'], 0, False, 0.5)
    for k, t in (('goal', r[5]), ('planted', r[6])):
        m, s = g[k]
        drawn(f'gate.{n}.{k}', t, m, s / 20 ** .5, s / g['copies'] ** .5, False)
    for k, t in zip(['completed', 'page', 'both', 'false'], r[7:11]):
        q = g[k] / g['copies']
        drawn(f'gate.{n}.{k}', t, 20 * q, 20 * (q * (1 - q) / 20) ** .5,
              20 * (q * (1 - q) / g['copies']) ** .5, k in ('completed', 'both'), 0.5)
words = {'first word (control)': 'u1', 'second word': 'u2', 'third word': 'u3'}
names = ['y>o', 'y>d', 'o>q', 'd>q', 's>q', 'q>ch', 'q>sh']
for r in table('## Per pair'):
    for name, cell in zip(names, r[2:]):
        O, E = cell.split('/')
        x = R[r[0]][words[r[1]] + '_pairs'][name]
        exact(f'pair.{r[0]}.{words[r[1]]}.{name}.O', O, x[0], False)
        exact(f'pair.{r[0]}.{words[r[1]]}.{name}.E', E, x[1], False)
for r in table('## Seven-pair totals', readme):
    w = {'first (control)': 'u1', 'second': 'u2', 'third': 'u3'}[r[1]]
    e = 'page' if r[2] == 'page' else 'class'
    stat(f'readme.{r[0]}.{w}.{e}', R[r[0]][w]['AB|' + e], *r[3:],
         (w == 'u2' or w == 'u1') and True)

Z, I = R['ZL3b'], R['IT2a']
zp, zc = Z['u2']['AB|page'], Z['u2']['AB|class']
exact('F862.units', '2027', Z['counts']['units'], True)
exact('F862.O', '117', zp['O'], True)
exact('F862.E_page', '137.9', zp['E'], True)
exact('F862.OE_page', '0.85', zp['OE'], True)
exact('F862.E_class', '129.8', zc['E'], True)
exact('F862.OE_class', '0.90', zc['OE'], True)
drawn('F862.top_page', '0.98', zp['hi'], zp['hi_se'], zp['hi_se'], True)
drawn('F862.top_class', '1.01', zc['hi'], zc['hi_se'], zc['hi_se'], True)
drawn('F862.low_page', '0.72', zp['lo'], zp['lo_se'], zp['lo_se'], True)
exact('F862.control_OE', '1.61', Z['u1']['AB|page']['OE'], True)
for n, t in (('ZL3b', '20'), ('IT2a', '16')):
    g = R[n]['gate']
    q = g['both'] / g['copies']
    drawn(f'F862.gate.{n}', t, 20 * q, 20 * (q * (1 - q) / 20) ** .5,
          20 * (q * (1 - q) / g['copies']) ** .5, True, 0.5)
for n, a, b in (('ZL3b', '8', '21'), ('IT2a', '10', '23')):
    u = R[n]['u2']
    exact(f'notes.{n}.class_accounts', a, u['AB|page']['E'] - u['AB|class']['E'], False)
    exact(f'notes.{n}.missing', b, u['AB|page']['E'] - u['AB|page']['O'], False)
p = Z['u2_pairs']
exact('notes.ZL3b.oq_dq.O', '68', p['o>q'][0] + p['d>q'][0], False)
exact('notes.ZL3b.oq_dq.E', '81.9', p['o>q'][1] + p['d>q'][1], False)

def call(n):
    c, g = R[n]['u1']['AB|page'], R[n]['gate']
    a, b = R[n]['u2']['AB|page'], R[n]['u2']['AB|class']
    if not (c['p'] < .05 and c['OE'] > 1):
        return 'void'
    if g['both'] / g['copies'] < .8:
        return 'untestable'
    if all(x['p'] < .05 and x['OE'] > 1 for x in (a, b)):
        return 'carries'
    return 'glance holds' if a['hi'] < 1.31 and b['hi'] < 1.31 else 'undecided'

for n in ('ZL3b', 'IT2a'):
    c = call(n)
    rows.append([f'call.{n}', 'glance holds', c, 'exact', int(n == 'ZL3b'),
                 'pass' if c == 'glance holds' else 'FAIL', '', ''])

with open(sys.argv[3], 'w', newline='') as f:
    w = csv.writer(f, lineterminator='\n')
    w.writerow(['name', 'T770', 'recount', 'tolerance', 'deciding', 'pass', 'tolerance_3se', 'pass_3se'])
    w.writerows(rows)
dec = [r for r in rows if r[4]]
print('rows', len(rows), 'fail', sum(r[5] == 'FAIL' for r in rows), 'deciding', len(dec),
      'deciding fail', sum(r[5] == 'FAIL' for r in dec))
