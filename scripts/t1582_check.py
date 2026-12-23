"""Compare T720's stored and printed values with a recount. Usage: t1582_check.py RECOUNT.json OUT.csv"""
import csv
import json
import math
import os
import random
import re
import sys

from t1582_stats import mean, pct, sd

T = os.path.join(os.path.dirname(__file__), '..', 'results', 't720')
R = json.load(open(sys.argv[1]))
ROWS = []
CELLS = ['1A', '2B', '3A', '3B', '5B', 'A-1A']


def tj(name):
    return json.load(open(os.path.join(T, name)))


def add(name, t, own, tol, dec):
    if own is None:
        ok = 'not run'
    elif isinstance(t, (str, bool)) or isinstance(own, (str, bool)):
        ok, tol = 'yes' if t == own else 'NO', 'exact'
    else:
        ok = 'yes' if abs(t - own) <= tol + 1e-12 else 'NO'
    ROWS.append([name, t, own, tol, 'yes' if dec else 'no', ok])


def draw(name, t, own, se_t, se_o, dec, half=0.0):
    add(name, t, own, 4 * math.sqrt(se_t ** 2 + se_o ** 2) + half, dec)


def count(name, t, own, n, dec):
    if own is None:
        return add(name, t, None, '', dec)
    p = (t + own + 1) / (2 * n + 2)
    se = math.sqrt(p * (1 - p) / n)
    add(name, t, own, n * 4 * math.sqrt(2) * se, dec)


def boot_se(values, stat):
    rng = random.Random(1582)
    return sd([stat([rng.choice(values) for _ in values]) for _ in range(2000)])


def bar_se(values):
    return boot_se(values, lambda v: pct(v, 95))


def zse(z):
    return math.sqrt((1 + z * z / 2) / 1000)


for r in ('ZL3b', 'IT2a'):
    real6, real10 = tj(f'real_6_{r}.json'), tj(f'real_10_{r}.json')
    own6 = R[f'real6_{r}_delete']
    for g, t in real6.items():
        o = own6[g]
        n = f'real6 {r} {g}'
        add(f'{n} lines', t['lines'], o['lines'], 0, False)
        add(f'{n} pairs', t['n'], o['n'], 0, False)
        pooled = r == 'ZL3b' and g == 'all'
        for key, se in (('oe0', 'se_oe0'), ('oe_m2', 'se_m2'), ('oe_p2', 'se_p2'), ('peak', 'se_peak')):
            draw(f'{n} {key}', t[key], o[key], o[se], o[se], pooled and key == 'peak')
        draw(f'{n} z0', t['z0'], o['z0'], zse(t['z0']), zse(o['z0']), pooled)
        add(f'{n} exact-expectation peak', t['fast_peak'], o['fast_peak'], 5e-5, False)
        boot = R.get(f'boot6_{r}', {}).get(g)
        for i, key in enumerate(('boot_lo', 'boot_hi')):
            se = R.get(f'boot6_se_{r}', {}).get(g, [None, None])[i]
            if boot and se is None:
                se = (t['boot_hi'] - t['boot_lo']) / 3.92 * math.sqrt(.025 * .975 / 1000) / .0584
            draw(f'{n} {key}', t[key], boot[i] if boot else None, se or 0, se or 0, False)
    for g, t in real10.items():
        for k, v in t['layouts'].items():
            o = R[f'real10_{r}'].get(g + k)
            n = f'real10 {r} {g}{k}'
            add(f'{n} words', v['words'], R[f'counts_{r}_delete'][g][k], 0, True)
            dec = g in ('all', '1', '2', '3') and (r == 'ZL3b' or (g != 'all' and not (g == '3' and k == 'A'))) \
                or (r == 'ZL3b' and g == '5')
            draw(f'{n} value', v['value'], o['value'], v['window_sd'] / math.sqrt(200), o['window_sd'] / math.sqrt(200), dec)
            draw(f'{n} window SD', v['window_sd'], o['window_sd'], v['window_sd'] / math.sqrt(398), o['window_sd'] / math.sqrt(398), False)
            for key in ('boot_lo', 'boot_hi'):
                se = (v['boot_hi'] - v['boot_lo']) / 3.92 * math.sqrt(.025 * .975 / 200) / .0584
                draw(f'{n} {key}', v[key], o[key], se, se, False)

gate = tj('gate.json')
for r in ('ZL3b', 'IT2a'):
    for c in CELLS:
        t = gate[f'10_{r}_{c}']
        o = R[f'gate10_{r}_{c}']
        rows = [json.loads(x) for x in open(os.path.join(T, f'gate10_{r}_{c}.jsonl'))]
        tb, th = [x['base'] for x in rows], [x['half'] for x in rows]
        verdict = c in ('1A', '2B', '3B')
        n = f'gate10 {r} {c}'
        add(f'{n} words', t['words'], o['words'], 0, True)
        k = c[-1]
        cal = tj('calib10.json')[k]
        draw(f'{n} q', t['q'], R['calib10'][k]['q'], R['calib10'][k]['se_q'], R['calib10'][k]['se_q'], True)
        draw(f'{n} bar', t['bar'], o['bar'], bar_se(tb), bar_se(o['base']), True)
        draw(f'{n} base mean', t['base_mean'], mean(o['base']), sd(tb) / math.sqrt(20), sd(o['base']) / math.sqrt(20), False)
        draw(f'{n} half-plant mean', t['half_mean'], mean(o['half']), sd(th) / math.sqrt(20), sd(o['half']) / math.sqrt(20), False)
        count(f'{n} half detected', t['half'], o['detected'], 20, True)
        add(f'{n} gate', t['pass'], o['detected'] >= 16, 0, True)
        for i in range(20):
            draw(f'{n} run {i} base', tb[i], o['base'][i], sd(tb), sd(o['base']), False)
            draw(f'{n} run {i} half', th[i], o['half'][i], sd(th), sd(o['half']), False)

md = open(os.path.join(T, 'score_tables.md')).read()
verdicts = {}
for sec in md.split('## ')[1:]:
    r = sec.split()[0]
    for line in sec.splitlines():
        f = [x.strip() for x in line.split('|')[1:-1]]
        if not f or f[0] not in CELLS:
            continue
        c, o = f[0], R[f'gate10_{r}_{f[0]}']
        g, k = c[:-1], c[-1]
        v = R[f'real10_{r}'][g + k]
        dec = c in ('1A', '2B', '3B') or (r == 'ZL3b' and c in ('3A', '5B'))
        n = f'score_tables {r} {c}'
        add(f'{n} words', int(f[1]), o['words'], 0, True)
        se = v['window_sd'] / math.sqrt(200)
        draw(f'{n} value', float(f[2]), v['value'], se, se, dec, 5e-5)
        draw(f'{n} scaled bar', float(f[3]), o['bar'], bar_se(o['base']), bar_se(o['base']), True, 5e-5)
        present = 'yes' if v['value'] > o['bar'] else 'no'
        add(f'{n} present', f[4], present, 0, True)
        count(f'{n} half detected', int(f[5].split('/')[0]), o['detected'], 20, True)
        add(f'{n} gate', f[6], 'testable' if o['detected'] >= 16 else 'untestable', 0, True)
        hand = min(x['value'] for key, x in R[f'real10_{r}'].items() if key[:-1] == g)
        draw(f'{n} hand value', float(f[8]), hand, se, se, False, 5e-4)
        add(f'{n} pooled-bar call', f[9], 'yes' if hand >= .777 else 'no', 0, False)
    tested = [g for g, c in (('1', '1A'), ('2', '2B'), ('3', '3B')) if R[f'gate10_{r}_{c}']['detected'] >= 16]
    pres = [g for g in tested if R[f'real10_{r}'][g + ('A' if g == '1' else 'B')]['value'] > R[f'gate10_{r}_{g}{"A" if g == "1" else "B"}']['bar']]
    verdicts[r] = ('untestable' if len(tested) < 2 else 'shared' if len(pres) == len(tested)
                   else "one hand's" if len(pres) == 1 else 'mixed')
    add(f'item 10 verdict {r}', 'shared', verdicts[r], 0, True)

c6, o6 = tj('calib6.json'), R['calib6']
pooled = R['real6_ZL3b_delete']['all']
ob, op = [x['base'] for x in o6['rows']], [x['planted'] for x in o6['rows']]
diag = sum((tj(f'diag6_{a}.json') for a in ('0_5', '5_10', '10_15')), [])
tb = [x['base'] for x in diag]
se_b, se_p = sd(ob) / math.sqrt(6), sd(op) / math.sqrt(6)
tse_p = sd(c6['planted_each']) / math.sqrt(6)
tse_b = sd(tb) / math.sqrt(6)
draw('calib6 real peak', c6['real_peak'], pooled['peak'], pooled['se_peak'], pooled['se_peak'], True)
draw('calib6 real z0', c6['real_z0'], pooled['z0'], zse(c6['real_z0']), zse(pooled['z0']), True)
draw('calib6 base', c6['base'], o6['base'], tse_b, se_b, True)
draw('calib6 halfway', c6['halfway'], o6['halfway'], tse_b / 2, se_b / 2, True)
slope = c6['cal_added'] / c6['frac']
se_f = sd([x['planted'] - x['base'] for x in o6['rows']]) / math.sqrt(3) / slope
draw('calib6 frac', c6['frac'], o6['frac'], se_f, se_f, False)
draw('calib6 added by exact expectation', c6['cal_added'], o6['cal_added'], se_f * slope, se_f * slope, False)
draw('calib6 planted', c6['planted'], o6['planted'], tse_p, se_p, True)
for i in range(6):
    draw(f'calib6 planted {i}', c6['planted_each'][i], op[i], sd(c6['planted_each']), sd(op), False)


def rel_se(planted, sp, sb, half):
    return math.sqrt((sp / half) ** 2 + (planted / half ** 2 * sb / 2) ** 2)


rt = rel_se(c6['planted'], tse_p, tse_b, c6['halfway'])
ro = rel_se(o6['planted'], se_p, se_b, o6['halfway'])
draw('calib6 relative error', c6['rel_err'], o6['rel_err'], rt, ro, True)
add('calib6 passes 10% check', c6['ok'], o6['rel_err'] <= .1, 0, True)
draw('F826 planted peak .0367', .0367, o6['planted'], tse_p, se_p, True, 5e-5)
draw('F826 halfway .0313', .0313, o6['halfway'], tse_b / 2, se_b / 2, True, 5e-5)
draw('F826 17% off', 17, 100 * o6['rel_err'], 100 * rt, 100 * ro, True, .5)
draw('F826 base peak +.0097', .0097, o6['base'], tse_b, se_b, True, 5e-5)

od = R['diag6']
for i in range(15):
    for key in ('base', 'planted'):
        v = [x[key] for x in diag]
        w = [x[key] for x in od]
        draw(f'diag6 {i} {key}', diag[i][key], od[i][key], sd(v), sd(w), False)
for label, fn, tv, ov, dec, half in (
        ('base mean +.0061', lambda x: x['base'], .0061, None, True, 5e-5),
        ('planted mean +.0357', lambda x: x['planted'], .0357, None, False, 5e-5),
        ('paired added +.0296', lambda x: x['planted'] - x['base'], .0296, None, False, 5e-5)):
    v, w = [fn(x) for x in diag], [fn(x) for x in od]
    draw(f'diag6 {label}', tv, mean(w), sd(v) / math.sqrt(15), sd(w) / math.sqrt(15), dec, half)
    ts = {'base mean +.0061': .0217, 'planted mean +.0357': .0210, 'paired added +.0296': .0050}[label]
    draw(f'diag6 SD of {label}', ts, sd(w), ts / math.sqrt(28), sd(w) / math.sqrt(28), dec, 5e-5)
ow = [x['planted'] - x['base'] for x in od]
ohalf = (mean([x['base'] for x in od]) + .0529) / 2
oplant = mean([x['planted'] for x in od])
sdb = sd([x['base'] for x in od]) / math.sqrt(15)
sdp = sd([x['planted'] for x in od]) / math.sqrt(15)
draw('diag6 halfway +.0295', .0295, ohalf, sd(tb) / math.sqrt(15) / 2, sdb / 2, False, 5e-5)
s = rel_se(oplant, sdp, sdb, ohalf)
draw('diag6 relative error 20.9%', 20.9, 100 * abs(oplant - ohalf) / ohalf, 100 * s, 100 * s, False, .05)
s = sd(ow) / math.sqrt(15) / .02645
draw('F826 plant adds about 12% more than targeted', 12, 100 * (mean(ow) / .02645 - 1), 100 * s, 100 * s, False, .5)

plan = open(os.path.join(T, 'plan.md')).read()
table = plan.split('| Reading | Hand | Peak bar |')[1].split('\n\n')[0]
for line in table.splitlines()[2:]:
    f = [x.strip() for x in line.split('|')[1:-1]]
    r, g = f[0], f[1]
    o = R.get(f'design_{r}_{g}')
    n = f'design {r} hand {g}'
    main = g in ('1', '2', '3')
    if o:
        draw(f'{n} peak bar', float(f[2]), o['bar'], bar_se(o['neg']), bar_se(o['neg']), False, 5e-4)
    count(f'{n} half detected', int(f[3]), o and o['detected'], 20, main)
    if o:
        add(f'{n} below 16 of 20', True, o['detected'] < 16, 0, main)
    if f[6] != '-':
        count(f'{n} full detected', int(f[6]), o.get('full_detected') if o else None, 20, False)
    if o and 'neg_z' in o:
        draw(f'{n} z0 bar', float(f[4]), o['z_bar'], bar_se(o['neg_z']), bar_se(o['neg_z']), False, 5e-3)
        count(f'{n} half detected by z0', int(f[5]), o['z_detected'], 20, False)
        if f[7] != '-':
            count(f'{n} full detected by z0', int(f[7]), o.get('full_z_detected'), 20, False)

real = R['real10_ZL3b']
for label, key, t in (('1A .778', '1A', .778), ('2B .822', '2B', .822), ('3B .803', '3B', .803), ('3A .751', '3A', .751), ('5 .776', '5B', .776)):
    se = real[key]['window_sd'] / math.sqrt(200)
    draw(f'F827 ZL {label}', t, real[key]['value'], se, se, True, 5e-4)
for label, t, fn, cells in (('scaled bar low .23', .23, min, CELLS), ('scaled bar high .27', .27, max, CELLS)):
    bars = {c: R[f'gate10_ZL3b_{c}'] for c in cells}
    c = fn(('1A', '2B', '3B'), key=lambda c: bars[c]['bar'])
    draw(f'F827 {label}', t, bars[c]['bar'], bar_se(bars[c]['base']), bar_se(bars[c]['base']), True, 5e-3)
for k, t in (('A', .705), ('B', .702)):
    draw(f'F827 q {k}', t, R['calib10'][k]['q'], R['calib10'][k]['se_q'], R['calib10'][k]['se_q'], True, 5e-4)
for k, cal in tj('calib10.json').items():
    o = R['calib10'][k]
    for key in ('planted', 'base', 'target', 'base_sd'):
        se = o['base_sd'] / math.sqrt(8 if key == 'base_sd' else 5) if key != 'planted' else o['planted_sd'] / math.sqrt(5)
        draw(f'calib10 {k} {key}', cal[key], o[key], se, se, False)

ctrl = tj('ctrl10.json')
for name, t in ctrl.items():
    o = R[f'ctrl10_{name}']
    n = f'ctrl10 {name}'
    add(f'{n} words', t['words'], o['words'], 0, False)
    se = o['window_sd'] / math.sqrt(200)
    draw(f'{n} real', t['real'], o['real'], se, se, True)
    draw(f'{n} bar', t['bar'], o['bar'], bar_se(o['base']), bar_se(o['base']), True)
    draw(f'{n} base mean', t['base_mean'], o['base_mean'], sd(o['base']) / math.sqrt(20), sd(o['base']) / math.sqrt(20), False)
    add(f'{n} clears its bar', True, o['real'] > o['bar'], 0, True)
names = list(ctrl)
for label, t, key, fn in (('Bible real low .34', .34, 'real', min), ('Bible real high .45', .45, 'real', max),
                          ('Bible bar low .21', .21, 'bar', min), ('Bible bar high .28', .28, 'bar', max)):
    o = R['ctrl10_' + fn(names, key=lambda x: R[f'ctrl10_{x}'][key])]
    se = o['window_sd'] / math.sqrt(200) if key == 'real' else bar_se(o['base'])
    draw(f'F827 {label}', t, o[key], se, se, True, 5e-3)

with open(sys.argv[2], 'w', newline='') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(['name', 'T720', 'recount', 'tolerance', 'deciding', 'pass'])
    w.writerows(ROWS)
fail = [x for x in ROWS if x[5] == 'NO']
print(len(ROWS), 'rows;', len(fail), 'fail;', sum(x[4] == 'yes' for x in ROWS), 'deciding;',
      sum(x[4] == 'yes' for x in fail), 'deciding fail;', sum(x[5] == 'not run' for x in ROWS), 'not run')
for x in fail:
    if x[4] == 'yes':
        print(x[:4])
