"""Compare T412d and T412d2 report values with a recount.
Usage: t1479_check.py REPO RECOUNT.json OUT.csv [target-draws-r] [target-draws-context] [target-draws-d2]"""
import csv, json, math, re, sys

repo, src, dst = sys.argv[1:4]
TR, TC, T2 = ([int(x) for x in sys.argv[4:7]] + [100, 100, 100])[:3] if len(sys.argv) > 4 else (100, 100, 100)
own = json.load(open(src))
OC = own.get('context_draws', 100)
rows = []


def add(name, target, got, tol, deciding, ok):
    rows.append([name, target, got, tol, 'yes' if deciding else 'no', 'pass' if ok else 'FAIL'])


def exact(name, target, got, deciding=True):
    add(name, target, got, 'exact', deciding, str(target) == str(got))


def near(name, text, got, se_own, ratio, deciding=True):
    """ratio = own draws / target draws"""
    h = .5 * 10 ** -len(text.split('.')[1]) if '.' in text else .5
    tol = 4 * se_own * math.sqrt(1 + ratio) + h
    add(name, text, f'{got:.4f}', f'{tol:.4f}', deciding, abs(float(text) - got) <= tol + 1e-12)


def number(cell):
    return re.fullmatch(r'\s*([+-][\d.]+) \((-?[\d.]+)\)\s*', cell).groups()


def ztol(z, n):
    return math.sqrt((1 + z * z / 2) / n)


def context(name, cell, res, tdraws, deciding, n):
    bits, z = number(cell)
    near(f'{name} bits', bits, res['bits'], res['sd'] / math.sqrt(n), n / tdraws, deciding)
    near(f'{name} z', z, res['z'], ztol(res['z'], n), n / tdraws, deciding)


def class_ok(target, res):
    if target == res['class']:
        return True
    z = [res[k]['z'] for k in ('prev', 'next')]
    top = max(z)
    tol = 4 * ztol(top, OC) * math.sqrt(2)
    near_cut = any(abs(top - c) <= tol for c in (3, 4))
    near_r = abs(res['R'] - .5) <= 4 * math.sqrt(2) * res['se_R']
    return near_cut or near_r


def key_of(section, name):
    if section == 'natural':
        return name.split(',')[0] + (' free' if 'free plant' in name else '')
    return f'{section}|{name}'


def table(path, two):
    section = None
    for line in open(f'{repo}/{path}'):
        if line.startswith('### Readings'):
            return
        if line.startswith('#'):
            title = line.lstrip('# ').strip()
            section = 'natural' if title.startswith('Natural') else title
            continue
        if not line.startswith('|') or line.startswith('|---') or line.startswith('| Switch'):
            continue
        c = [x.strip() for x in line.strip().strip('|').split('|')]
        key = key_of(section, c[0])
        res = own['natural' if section == 'natural' else 'voynich'].get(key)
        tag = f'{"T412d2" if two else "T412d"} {key}'
        dec = not two
        if res is None:
            add(f'{tag} row', 'present', 'absent', 'exact', dec, False)
            continue
        exact(f'{tag} tokens', c[1], res['tokens'], dec)
        if two:
            near(f'{tag} movable', c[2], res['movable'], 0, 1, False)
            context(f'{tag} prev', c[3], res['prev2'], T2, False, 100)
            context(f'{tag} next', c[4], res['next2'], T2, False, 100)
            continue
        vals = [v.split() for v in c[2].split(', ')]
        # the report prints at most three values
        exact(f'{tag} value order', ' '.join(v[0] for v in vals), ' '.join(k for k, _ in res['values'][:3]))
        got = dict(res['values'])
        for v, share in vals:
            # the planted shares depend on the draw
            p = got.get(v, 0)
            near(f'{tag} share {v}', share, p, math.sqrt(p * (1 - p) / res['tokens']) if 'free' in key else 0, 1)
        R, lo, hi = re.match(r'(-?[\d.]+) \((-?[\d.]+) to (-?[\d.]+)\)', c[3]).groups()
        near(f'{tag} R', R, res['R'], res['se_R'], 100 / TR)
        se = math.hypot(res['se_R'], 1.96 * res['sdh'] / math.sqrt(398))
        near(f'{tag} R low', lo, res['lo'], se, 100 / TR)
        near(f'{tag} R high', hi, res['hi'], se, 100 / TR)
        for i, part in enumerate(('prev', 'next', 'page')):
            context(f'{tag} {part}', c[4 + i], res[part], TC, True, OC)
        want = c[7]
        add(f'{tag} class', want, res['class'], 'threshold', True, class_ok(want, res))


table('results/t412d/t412d.md', False)
table('results/t412d2/t412d2.md', True)

V = own['voynich']
switches = ['e-run', 'i-run', 'k/t', 'ch/sh', 'q before o', 'a/o before closer', 'l/r last', 'd before final y']


def verdict(lang, sw):
    a, b = V[f'ZL {lang}|{sw}']['class'], V[f'IT {lang}|{sw}']['class']
    return a if a == b else 'undecided'


section = False
for line in open(f'{repo}/results/t412d/t412d.md'):
    section |= line.startswith('### Readings')
    c = [x.strip() for x in line.strip().strip('|').split('|')]
    if section and c[0] in switches:
        for i, lang in enumerate('AB'):
            got = verdict(lang, c[0])
            ok = got == c[3 + i] or all(class_ok(c[3 + i], V[f'{t} {lang}|{c[0]}']) for t in ('ZL', 'IT'))
            add(f'T412d map {lang} {c[0]}', c[3 + i], got, 'threshold', True, ok)

N = own['natural']
if N:
    agree = []
    for language in ('Latin', 'Italian', 'German'):
        agree.append(any(r['class'] in ('spelled', 'context-set') and max(r['prev']['z'], r['next']['z']) >= 4
                         for k, r in N.items() if k.startswith(f'{language} final') and not k.endswith('free')))
    free = [r['class'] for k, r in N.items() if k.endswith('free')]
    exact('T412d control agreement in every language', True, all(agree))
    exact('T412d control free plant', 'free stroke', free[0] if free else None)


def rows_of(pred):
    return [r for k, r in V.items() if pred(*k.split('|'))]


# F446's summary ranges, judged on the end values with the own SE of that cell
def span(name, cells, field, lo, hi, deciding, ratio):
    pts = [(field(r), r) for r in cells]
    for label, text, (got, r) in (('low', lo, min(pts, key=lambda p: p[0])), ('high', hi, max(pts, key=lambda p: p[0]))):
        se_end = r['se_R'] if deciding else ztol(got, 100)
        near(f'{name} {label}', text, got, se_end, ratio, deciding)


def most(c, sw):
    return sw != 'a/o before closer' and not (sw == 'd before final y' and c.endswith('A'))


span('F446 word share, most choices', rows_of(most), lambda r: r['R'], '.02', '.21', True, 100 / TR)
for c, r in V.items():
    cell, sw = c.split('|')
    if sw == 'a/o before closer':
        near(f'F446 a/o share {cell}', '.45', r['R'], r['se_R'], 100 / TR)
    if sw == 'd before final y' and cell.endswith('A'):
        near(f'F446 d share {cell}', '.57', r['R'], r['se_R'], 100 / TR)
if N:
    span('F446 natural share', [r for k, r in N.items() if not k.endswith('free')],
         lambda r: r['R'], '.44', '.89', True, 100 / TR)


def nb(r):
    return max((r['prev2'], r['next2']), key=lambda x: x['z'])['z']


def zspan(name, lang, sw, part, lo, hi):
    pts = []
    for t in ('ZL', 'IT'):
        r = V[f'{t} {lang}|{sw}']
        pts.append(r[part]['z'] if part else nb(r))
    for label, text, got in (('low', lo, min(pts)), ('high', hi, max(pts))):
        near(f'F446 T412d2 {name} {label}', text, got, ztol(got, 100), 100 / T2, False)


for t in ('ZL', 'IT'):
    for sw in ('q before o', 'ch/sh', 'a/o before closer', 'l/r last'):
        z = nb(V[f'{t} A|{sw}'])
        slack = 4 * ztol(z, 100) * math.sqrt(2)
        add(f'F446 T412d2 {t} A {sw} z 2 to 5', '2..5', f'{z:.2f}', f'{slack:.4f}', False, 2 - slack <= z <= 5 + slack)
zspan('B q prev', 'B', 'q before o', 'prev2', '26', '28')
zspan('B l/r next', 'B', 'l/r last', 'next2', '19', '19')
zspan('B a/o', 'B', 'a/o before closer', None, '7.7', '7.7')
zspan('B ch/sh', 'B', 'ch/sh', None, '5.3', '6.4')
zspan('B k/t', 'B', 'k/t', None, '4.0', '5.9')
zspan('B d', 'B', 'd before final y', None, '4.6', '5.2')
for t in ('ZL', 'IT'):
    for sw in ('e-run', 'i-run'):
        add(f'F446 T412d2 {t} B {sw} z <= 2', '<= 2', f'{nb(V[f"{t} B|{sw}"]):.2f}', 'bound', False,
            nb(V[f'{t} B|{sw}']) <= 2 + 4 * ztol(2, 100) * math.sqrt(2))

w = csv.writer(open(dst, 'w', newline=''), lineterminator='\n')
w.writerow(['name', 'T412', 'recount', 'tolerance', 'deciding', 'pass'])
w.writerows(rows)
for dec in ('yes', 'no'):
    sel = [r for r in rows if r[4] == dec]
    print('deciding' if dec == 'yes' else 'not deciding', sum(r[5] == 'pass' for r in sel), 'of', len(sel))
for r in rows:
    if r[5] == 'FAIL':
        print(r)
