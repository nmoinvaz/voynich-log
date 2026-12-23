"""T1528: compare T692's printed values with the recount. Plan: results/t1528/plan.md.
Usage: python3 -B t1528_checks.py CONV.json DL REPO_ROOT OUTDIR"""
import csv, json, math, re, statistics, sys
import t1528_conv as C

conv, dl, root, outdir = sys.argv[1:]
R = json.load(open(conv))
rows = []
DEC = ('1', '2', '3')
rt = math.sqrt


def add(name, t, own, tol, deciding, ok, where):
    rows.append([name, t, own, tol, 'yes' if deciding else 'no', 'pass' if ok else 'FAIL', where])


def exact(name, t, own, deciding, where):
    add(name, t, own, 'exact', deciding, str(t) == str(own), where)


def draw(name, printed, own, se_t, se_own, deciding, where):
    text = str(printed)
    half = .5 * 10 ** -len(text.split('.')[1]) if '.' in text else 0
    tol = 4 * rt(se_t ** 2 + se_own ** 2) + half
    add(name, text, f'{own:.6g}', f'{tol:.4g}', deciding, abs(float(text) - own) <= tol + 1e-12, where)


def count(name, t, own, deciding, where):
    if t in (0, 20) or own in (0, 20):
        p = (t + own + 1) / 42
        se_t = se_o = rt(p * (1 - p) / 20)
    else:
        se_t, se_o = rt(t / 20 * (1 - t / 20) / 20), rt(own / 20 * (1 - own / 20) / 20)
    tol = 4 * rt(se_t ** 2 + se_o ** 2) * 20
    add(name, t, own, f'{tol:.3g} of 20', deciding, abs(t - own) <= tol + 1e-12, where)


def z_se(z):
    return rt((1 + z * z / 2) / 1000)


def oe_se(x, d):
    return x['exact']['rel'][d] / rt(1000)


def peak_se(x):
    return rt(x['exact']['rel']['0'] ** 2 * x['oe0'] ** 2 + (x['exact']['rel']['-2'] ** 2 + x['exact']['rel']['2'] ** 2) / 4) / rt(1000)


def q_se(v, q):
    n = len(v)
    i = round(q * (n - 1))
    lo, hi = max(0, i - n // 100 - 1), min(n - 1, i + n // 100 + 1)
    return rt(q * (1 - q) / n) * max(v[hi] - v[lo], 1e-9) / ((hi - lo) / n)


def yn(b):
    return 'yes' if b else 'no'


def passes(x):
    return sum(r['positive'] for r in x)


def gate_pass(g, kind):
    return passes(g['runs'][kind]) >= 16 and passes(g['runs']['neg']) <= 2


def verdict(rd, kind):
    t = [g for g in C.GROUPS[1:] if gate_pass(R[rd][g]['gate'], kind)]
    if len(t) < 2:
        return 'untestable'
    p = [g for g in t if R[rd][g]['item6']['positive']]
    return 'shared' if len(p) == len(t) else "one hand's" if len(p) == 1 else 'mixed'


path = 'results/t692/score_tables.md'
lines = open(f'{root}/{path}', encoding='utf-8').read().split('\n')
reading, item = None, 'gate'
for n, line in enumerate(lines, 1):
    where = f'{path}:{n}'
    cell = [c.strip() for c in line.strip().strip('|').split('|')]
    if line.startswith('### '):
        reading = line[4:]
    elif line.startswith('Item 6 ('):
        item = '6'
    elif line.startswith('Item 10 ('):
        item = '10'
    m = re.match(r'- (ZL3b|IT2a)_(\S+): peak (.*); z0 (.*)', line)
    if m:
        rd, g = m[1], m[2]
        for kind, p, z in zip(('neg', 'half', 'full'), m[3].split(' / '), m[4].split(' / ')):
            runs = R[rd][g]['gate']['runs'][kind]
            for what, printed in (('peak', p), ('z0', z)):
                vals = [r[what] for r in runs]
                se = statistics.stdev(vals) / rt(20)
                deciding = rd == 'ZL3b' and g in DEC and what == 'z0' and kind == 'full'
                draw(f'{rd} {g} gate {kind} mean {what}', printed, statistics.mean(vals), se, se, deciding, where)
        continue
    if not line.startswith('|') or cell[0] in ('Reading', 'Hand') or set(cell[0]) <= set('-:'):
        continue
    if item == 'gate':
        rd, g = cell[0], cell[1]
        G = R[rd][g]['gate']
        zl = rd == 'ZL3b'
        exact(f'{rd} {g} lines (gate table)', int(cell[2]), R[rd][g]['lines'], zl, where)
        for k, kind in enumerate(('half', 'full')):
            c = G['cal'][kind]
            draw(f'{rd} {g} plant share {kind}', cell[3].split(' / ')[k], c['frac'], c['frac_se'], c['frac_se'], False, where)
            draw(f'{rd} {g} added peak {kind}', cell[4].split(' / ')[k], c['added'], c['added_se'], c['added_se'], False, where)
        for col, kind in ((5, 'half'), (6, 'full'), (7, 'neg')):
            count(f'{rd} {g} detected {kind}', int(cell[col]), passes(G['runs'][kind]), zl and (g in DEC or kind == 'neg'), where)
        for col, kind, label in ((8, 'half', 'rule'), (9, 'full', 'E1')):
            exact(f'{rd} {g} gate {label}', cell[col], 'testable' if gate_pass(G, kind) else 'untestable', zl and label == 'rule', where)
    elif item == '6':
        g = cell[0]
        x = R[reading][g]['item6']
        dec = reading == 'ZL3b' and g in ('all',) + DEC
        exact(f'{reading} {g} lines', int(cell[1]), R[reading][g]['lines'], reading == 'ZL3b', where)
        exact(f'{reading} {g} pairs', int(cell[2]), x['n'], reading == 'ZL3b', where)
        draw(f'{reading} {g} item6 O/E d0', cell[3], x['oe0'], oe_se(x, '0') * x['oe0'], oe_se(x, '0') * x['oe0'],
             reading == 'ZL3b' and g in ('1', '2', '3', '5'), where)
        draw(f'{reading} {g} item6 peak', cell[4], x['peak'], peak_se(x), peak_se(x), dec, where)
        for k, (q, name) in enumerate(((.025, 'boot_lo'), (.975, 'boot_hi'))):
            se = q_se(x['boot_all'], q)
            draw(f'{reading} {g} item6 {name}', cell[5].strip('[]').split(', ')[k], x[name], se, se, False, where)
        draw(f'{reading} {g} item6 z0', cell[6], x['z0'], z_se(float(cell[6])), z_se(x['z0']), dec, where)
        exact(f'{reading} {g} item6 positive', cell[7], yn(x['positive']), dec, where)
        if g != 'all':
            for col, kind in ((8, 'half'), (9, 'full')):
                exact(f'{reading} {g} item6 table gate {kind}', cell[col], 'pass' if gate_pass(R[reading][g]['gate'], kind) else 'fail',
                      reading == 'ZL3b' and kind == 'half', where)
    else:
        g = cell[0]
        x = R[reading][g]['item10']
        dec = reading == 'ZL3b' and g in ('all',) + DEC
        for part in cell[1].split('; '):
            lay, words, value = re.match(r'(\w): (\d+), ([\d.]+)', part).groups()
            y = x['layouts'][lay]
            exact(f'{reading} {g} item10 {lay} words', int(words), y['words'], reading == 'ZL3b', where)
            se = y['draw_sd'] / rt(200)
            draw(f'{reading} {g} item10 {lay} value', value, y['value'], se, se, dec, where)
        y = x['layouts'][x['low']]
        se = y['draw_sd'] / rt(200)
        draw(f'{reading} {g} item10 hand value', cell[2], x['value'], se, se, dec, where)
        for k, (q, name) in enumerate(((.025, 'boot_lo'), (.975, 'boot_hi'))):
            low = min(x['layouts'].values(), key=lambda v: v[name])
            se = q_se(low['boot_all'], q)
            draw(f'{reading} {g} item10 {name}', cell[3].strip('[]').split(', ')[k], low[name], se, se, False, where)
        sd = max(v['window_sd'] for v in x['layouts'].values())
        draw(f'{reading} {g} item10 window SD', cell[4], sd, sd / rt(400), sd / rt(400), False, where)
        exact(f'{reading} {g} item10 >= .777', cell[5], yn(x['positive']), dec, where)
    if line.startswith('Item 6 verdict'):
        pass
for n, line in enumerate(lines, 1):
    m = re.match(r'Item 6 verdict, rule as written: (\w+); exploratory E1 gate: (\w+)\.', line)
    if m:
        rd = 'ZL3b' if 'ZL3b_6_done' not in [r[0] for r in rows] and not any(r[0] == 'ZL3b item6 verdict' for r in rows) else 'IT2a'
        exact(f'{rd} item6 verdict', m[1], verdict(rd, 'half'), rd == 'ZL3b', f'{path}:{n}')
        exact(f'{rd} item6 verdict E1', m[2], verdict(rd, 'full'), False, f'{path}:{n}')

plan = 'results/t692/plan.md'
for n, line in enumerate(open(f'{root}/{plan}', encoding='utf-8'), 1):
    m = re.match(r'\| (1|2|3|5|A-1) \| ([\d,]+) \| ([\d,]+) \| ([\d,]+) \| (\d+) \| ([AB, ]+) \|', line)
    if m:
        g, x = m[1], R['ZL3b'][m[1]]
        for k, i in (('words', 3), ('words2', 4), ('pages', 5)):
            exact(f'ZL3b {g} {k}', int(m[i].replace(',', '')), x[k], True, f'{plan}:{n}')
        exact(f'ZL3b {g} layouts', m[6], ', '.join(sorted(x['item10']['layouts'])), False, f'{plan}:{n}')

# F804 numbers not printed in the tables above, or printed to more places there
F = 'findings.csv:F804'
z = R['ZL3b']
x = z['all']['item6']
draw('F804 pooled item6 peak', '0.0529', x['peak'], peak_se(x), peak_se(x), True, F)
draw('F804 pooled item6 z0', '7.12', x['z0'], z_se(7.12), z_se(x['z0']), True, F)
y = z['all']['item10']['layouts']['A']
draw('F804 pooled item10', '0.7768', z['all']['item10']['value'], y['draw_sd'] / rt(200), y['draw_sd'] / rt(200), True, F)
y = z['3']['item10']['layouts']['A']
exact('F804 hand 3 A words', 728, y['words'], True, F)
draw('F804 hand 3 A value', '0.751', y['value'], y['draw_sd'] / rt(200), y['draw_sd'] / rt(200), True, F)
p = R['pooled_checks']
c = z['1']['gate']['cal']['half']
draw('F804 pooled calibration added peak', '0.0278', p['cal_added'], c['added_se'], c['added_se'], False, F)
for name, t, own in (('min', '1.07', min), ('max', '1.17', max)):
    v = own(z[g]['item6']['oe0'] for g in ('1', '2', '3', '5'))
    se = max(oe_se(z[g]['item6'], '0') * z[g]['item6']['oe0'] for g in ('1', '2', '3', '5'))
    draw(f'F804 hand O/E {name}', t, v, se, se, False, F)

# T692's fixture log
base = C.shuffled_base(C.by_hand(C.load(dl, 'ZL3b-n.txt'), C.hands(dl))['1'], 1)
log = 'results/t692/fixture.log'
for name, printed, own in (('fixture base peak', '-0.06', C.exact(base)['peak']),
                           ('fixture planted peak', '1.1049', C.exact(C.plant(base, .5, 5))['peak']),
                           ('fixture pooled share', '0.006', p['cal_frac']), ('fixture pooled added', '0.0278', p['cal_added']),
                           ('fixture unplanted pooled peak', '-0.015', p['base_peak']), ('fixture unplanted pooled z0', '-0.8', p['base_z0'])):
    draw(name, printed, own, 0, 0, False, log)

# gate texts against T692's saved runs: peak by exact expectation must be the same number
for rd in ('ZL3b', 'IT2a'):
    for g in C.GROUPS[1:]:
        for kind, runs in R[rd][g]['gate']['runs'].items():
            f = f'results/t692/gate/gate_{rd}_{g}_{kind}.jsonl'
            theirs = [json.loads(s) for s in open(f'{root}/{f}')]
            same = sum(abs(a['fast'] - b['peak']) < 1e-9 for a, b in zip(theirs, runs))
            exact(f'{rd} {g} {kind} gate texts with identical exact peak', 20, same, False, f)

with open(f'{outdir}/checks.csv', 'w', newline='') as f:
    w = csv.writer(f, lineterminator='\n')
    w.writerow(['name', 'T692', 'recount', 'tolerance', 'deciding', 'pass', 'source'])
    w.writerows(rows)
dec = [r for r in rows if r[4] == 'yes']
print('rows', len(rows), 'deciding', len(dec), 'deciding failed', sum(r[5] == 'FAIL' for r in dec),
      'all failed', sum(r[5] == 'FAIL' for r in rows))
for r in rows:
    if r[5] == 'FAIL':
        print(r)
