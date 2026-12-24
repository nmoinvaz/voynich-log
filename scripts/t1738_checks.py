"""Compare every T434l value with the recount, under the tolerances of results/t1738/plan.md."""
import csv, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'results/t1738')
REPORT = open(os.path.join(ROOT, 'results/t434/t434l.md')).read()

own = {}
for f in ('pours.txt', 'manuscript.txt'):
    for line in open(os.path.join(OUT, f)):
        parts = line.rstrip('\n').split('\t')
        key = tuple(x for x in parts if '=' not in x)
        own[key] = {k: (v if v in ('True', 'False') else float(v))
                    for k, v in (x.split('=') for x in parts if '=' in x)}

rows = []


def add(name, target, recount, tol, deciding):
    ok = abs(float(target) - recount) <= tol + 1e-9
    rows.append((name, target, f'{recount:.6g}', f'{tol:.6g}', 'yes' if deciding else 'no', 'pass' if ok else 'FAIL'))


def exact(name, target, value, deciding):
    digits = len(str(target).partition('.')[2])
    ok = f'{value:.{digits}f}' == f'{float(target):.{digits}f}'
    rows.append((name, target, f'{value:.6g}', '0', 'yes' if deciding else 'no', 'pass' if ok else 'FAIL'))


def se(p, n, tp=None, tn=None):
    """Binomial SE of a share; pooled where either run sits at 0 or 1."""
    tp, tn = (p, n) if tp is None else (tp, tn)
    if p in (0, 1) or tp in (0, 1):
        pb = (round(tp * tn) + round(p * n) + 1) / (tn + n + 2)
        return (pb * (1 - pb) / n) ** 0.5
    return (p * (1 - p) / n) ** 0.5


def share(name, target, p, n, deciding):
    t = float(target)
    add(name, target, p, 4 * (se(t, n, p, n) ** 2 + se(p, n, t, n) ** 2) ** 0.5 + 0.0005, deciding)


def endpoint(name, target, value, row, pour, deciding):
    if float(target) == 0 and value == 0:
        return exact(name, target, value, deciding)
    e = 0.0845 * row['se_boot']
    var = e * e + (se(row['W'], row['n']) ** 2 if pour else 0)
    add(name, target, value, 4 * (2 * var) ** 0.5 + 0.0005, deciding)


NAMES = {'own words poured, greedy': 'own_greedy', 'own words poured, fit': 'own_fit',
         'Naibbe poured, greedy': 'naibbe_greedy', 'Naibbe poured, fit': 'naibbe_fit',
         'Timm poured, greedy': 'timm_greedy', 'Timm poured, fit': 'timm_fit',
         'own words poured, greedy, widow pulled up': 'own_greedy_pulled'}
CELL = r'([\d.]+) \(([\d.]+) to ([\d.]+)\)'

for ed in ('ZL', 'IT2a'):
    block = REPORT.split(f'### {ed}: ')[1].split('\n### ')[0]
    paras = int(block.split()[0])
    exact(f'{ed} paragraphs', str(paras), own[ed, 'voynich']['n'], True)

    pt = {}
    for label, tag in NAMES.items():
        n, w, lo, hi = re.search(rf'\| {label} \| (\d+) \| {CELL} \|', block).groups()
        r = own[ed, tag]
        pt[tag] = float(w)
        exact(f'{ed} {tag} paragraphs', n, r['n'], False)
        share(f'{ed} {tag} W', w, r['W'], paras, True)
        endpoint(f'{ed} {tag} CI low', lo, r['lo'], r, True, True)
        endpoint(f'{ed} {tag} CI high', hi, r['hi'], r, True, True)

    six = [t for t in NAMES.values() if t != 'own_greedy_pulled']
    wp = own[ed, 'own_greedy_pulled']
    chi, clo = re.search(r'CI upper ([\d.]+) vs lowest no-control CI lower ([\d.]+): pass', block).groups()
    gate, bar = own[ed, 'gate'], own[ed, 'bar']
    endpoint(f'{ed} gate widow CI high', chi, gate['widow_hi'], wp, True, True)
    low = min(six, key=lambda t: own[ed, t]['lo'])
    endpoint(f'{ed} gate lowest pour CI low', clo, gate['lowest_lo'], own[ed, low], True, True)
    exact(f'{ed} gate passes', '1', float(gate['pass'] == 'True'), True)

    W0t, Wct, bart = re.search(r'W0 ([\d.]+), Wc ([\d.]+), bar ([\d.]+)\.', block).groups()
    v_t = sum(se(pt[t], paras) ** 2 for t in six) / 36
    v_o = sum(se(own[ed, t]['W'], paras) ** 2 for t in six) / 36
    add(f'{ed} W0', W0t, bar['W0'], 4 * (v_t + v_o) ** 0.5 + 0.0005, True)
    share(f'{ed} Wc', Wct, bar['Wc'], paras, True)
    c_t = se(float(Wct), paras) ** 2
    c_o = se(bar['Wc'], paras) ** 2
    add(f'{ed} bar', bart, bar['bar'], 4 * (((v_t + c_t) + (v_o + c_o)) / 4) ** 0.5 + 0.0005, True)

    for tag, label in (('voynich', ''), ('voynich_A', ', A'), ('voynich_B', ', B')):
        n, w, lo, hi = re.search(rf'\| Voynich {ed}{label} \| (\d+) \| {CELL} \|', block).groups()
        r = own[ed, tag]
        exact(f'{ed} {tag} paragraphs', n, r['n'], True)
        exact(f'{ed} {tag} W', w, r['W'], True)
        endpoint(f'{ed} {tag} CI low', lo, r['lo'], r, False, True)
        endpoint(f'{ed} {tag} CI high', hi, r['hi'], r, False, True)
    exact(f'{ed} call: Voynich CI high below bar', '1', float(own[ed, 'voynich']['hi'] < bar['bar']), True)

def count(name, target, value, total, deciding):
    p = (value + float(target)) / (2 * total)
    add(name, target, value, 4 * (2 * total * p * (1 - p)) ** 0.5 + 0.5, deciding)


for ed in ('ZL', 'IT2a'):
    block = REPORT.split(f'### {ed}: ')[1].split('\n### ')[0]
    paras = int(block.split()[0])
    g = re.search(r'last line 1-2 words ([\d.]+) \(n (\d+)\), 3\+ words ([\d.]+) \(n (\d+)\)\. Own-word greedy pour: '
                  r'([\d.]+) \(n (\d+)\), ([\d.]+) \(n (\d+)\)', block).groups()
    for i, kind in enumerate(('short', 'long')):
        v = own[ed, 'voynich', f'squeeze_{kind}']
        exact(f'{ed} squeeze {kind} ratio', g[2 * i], v['ratio'], False)
        exact(f'{ed} squeeze {kind} n', g[2 * i + 1], v['n'], False)
        o = own[ed, 'own_greedy', f'squeeze_{kind}']
        add(f'{ed} pour squeeze {kind} ratio', g[4 + 2 * i], o['ratio'], 4 * 2 ** 0.5 * o['se'] + 0.0005, False)
        count(f'{ed} pour squeeze {kind} n', g[5 + 2 * i], o['n'], paras, False)
    counts = {'ZL': ((0, 13, 23), (41, 33, 37)), 'IT2a': ((2, 14, 34), (51, 55, 36))}[ed]
    for k in (1, 2, 3):
        exact(f'{ed} manuscript last lines of {k}', str(counts[0][k - 1]), own[ed, 'voynich', f'last_{k}']['n'], False)
        count(f'{ed} pour last lines of {k}', str(counts[1][k - 1]), own[ed, 'own_greedy', f'last_{k}']['n'], paras, False)

for ed, lone, n, pct in (('ZL', 11, 736, '1.5'), ('IT2a', 14, 771, '1.8')):
    r = own[ed, 'any_locus']
    exact(f'{ed} any-locus lone ends', str(lone), r['lone'], False)
    exact(f'{ed} any-locus paragraph ends', str(n), r['n'], False)
    exact(f'{ed} any-locus percent', pct, 100 * r['lone'] / r['n'], False)

t = own['timm', 'own_last_lines']
exact('Timm own last lines', '218', t['n'], False)
exact('Timm own W', '0.000', t['lone'] / t['n'], False)


def adden(name, target, ed, tag, key):
    exact(name, target, own[ed, f'addendum_{tag}'][key], False)


for ed, two, above, n in (('ZL', '.911', '.909', 24), ('IT2a', '.912', '.902', 34)):
    adden(f'{ed} addendum short two above', two, ed, 'short_all', 'two_above')
    adden(f'{ed} addendum short above', above, ed, 'short_all', 'above')
    adden(f'{ed} addendum short n', str(n), ed, 'short_all', 'n')
    for key in ('two_above', 'above'):
        v = own[ed, 'addendum_long_all'][key]
        rows.append((f'{ed} addendum 4+ words {key} in .98-.99', '.98-.99', f'{v:.6g}', '0', 'no',
                     'pass' if f'{v:.2f}' in ('0.98', '0.99') else 'FAIL'))
for ed, a, na, b, nb in (('ZL', '.87', 15, '.98', 9), ('IT2a', '.88', 23, '.95', 11)):
    adden(f'{ed} addendum A above', a, ed, 'short_A', 'above')
    adden(f'{ed} addendum A n', str(na), ed, 'short_A', 'n')
    adden(f'{ed} addendum B above', b, ed, 'short_B', 'above')
    adden(f'{ed} addendum B n', str(nb), ed, 'short_B', 'n')

# summary.md, "What it says" and exploratory lines
adden('summary.md: A two above (quoted .91)', '.91', 'ZL', 'short_A', 'two_above')
adden('summary.md: A above (quoted .91)', '.91', 'ZL', 'short_A', 'above')

# finding F504 and the summary.md row
six = ('own_greedy', 'own_fit', 'naibbe_greedy', 'naibbe_fit', 'timm_greedy', 'timm_fit')
for label, target, pick in (('lowest', '.068', min), ('highest', '.103', max)):
    ed, tag = pick(((e, t) for e in ('ZL', 'IT2a') for t in six), key=lambda k: own[k]['W'])
    share(f'F504 {label} pour W', target, own[ed, tag]['W'], int(own[ed, tag]['n']), True)
for ed, lone, n, w, pulled, bar in (('ZL', '0', '398', '.000', '.013', '.050'), ('IT2a', '2', '513', '.004', '.021', '.054')):
    r = own[ed, 'voynich']
    exact(f'F504 {ed} lone paragraphs', lone, r['hits'], True)
    exact(f'F504 {ed} paragraphs', n, r['n'], True)
    exact(f'F504 {ed} W', w, r['W'], True)
    share(f'F504 {ed} pulled-up W', pulled, own[ed, 'own_greedy_pulled']['W'], int(n), True)
    add(f'F504 {ed} bar', bar, own[ed, 'bar']['bar'], float(next(x for x in rows if x[0] == f'{ed} bar')[3]), True)

with open(os.path.join(OUT, 'checks.csv'), 'w', newline='') as f:
    w = csv.writer(f, lineterminator='\n')
    w.writerow(('name', 'target', 'recount', 'tolerance', 'deciding', 'pass'))
    w.writerows(rows)

dec = [r for r in rows if r[4] == 'yes']
print(f'values {len(rows)}, deciding {len(dec)}, deciding failed {sum(r[5] != "pass" for r in dec)}, '
      f'other failed {sum(r[5] != "pass" for r in rows if r[4] == "no")}')
for r in rows:
    if r[5] != 'pass':
        print('FAIL', *r)
