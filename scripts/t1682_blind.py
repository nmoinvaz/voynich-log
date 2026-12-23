"""T1682: compare the recount with T1667's printed values. usage: t1682_blind.py RUNDIR OUTCSV
Targets are copied from results/t1667/README.md and results/t1665/README.md. Tolerances are those
fixed in results/t1682/plan.md."""
import sys, json, math, csv, os

run, outcsv = sys.argv[1:3]
C = json.load(open(os.path.join(run, 'counts.json')))
CT = {}
FC = {}
for n in ('ZL3b', 'IT2a'):
    CT[n] = json.load(open(os.path.join(run, 'controls_%s.json' % n)))[n]
    FC[n] = json.load(open(os.path.join(run, 'forecast_%s.json' % n)))[n]
fl = lambda x: float(x)

T = {  # target values
    'ZL3b': dict(lines=4024, pages=196, tp=3234, ip=22220, to=6, io=246, E_t=10.1, E_i=201.7, OE_t=0.59, OE_i=1.22,
                 R=0.49, lo=0.09, hi=1.11, rate=12.3, plant=32, planted=20, plain=1, fore=200, shufF=73, plainF=30,
                 A=(0.29, 0.00, 0.78), B=(0.73, 0.00, 1.96), lit=(0.87, 0.17, 1.99), incl=19, incl0=17),
    'IT2a': dict(lines=4023, pages=196, tp=3262, ip=21889, to=8, io=250, E_t=9.4, E_i=197.3, OE_t=0.86, OE_i=1.27,
                 R=0.68, lo=0.24, hi=1.30, rate=11.8, plant=33, planted=20, plain=1, fore=200, shufF=70, plainF=41,
                 A=(0.52, 0.12, 1.08), B=(0.91, 0.00, 2.24), lit=(1.23, 0.42, 2.38), incl=17, incl0=14),
}
LOCI = {'ZL3b': ['f47v.11/f47v.12 chy', 'f78v.22/f78v.23 qol', 'f82r.3/f82r.4 qokaiin', 'f84r.22/f84r.23 dar',
                 'f84r.39/f84r.40 qokeedy', 'f87r.13/f87r.14 daiin'],
        'IT2a': ['f6r.3/f6r.4 dar', 'f35v.16/f35v.17 daiin', 'f78v.22/f78v.23 qol', 'f82r.3/f82r.4 qokaiin',
                 'f84r.22/f84r.23 dar', 'f84r.39/f84r.40 qokeedy', 'f87r.13/f87r.14 daiin', 'f90r2.5/f90r2.6 daiin']}

rows = []


def add(name, tr, deciding, target, mine, tol, kind):
    if kind == 'exact':
        ok = str(target) == str(mine)
    else:
        ok = abs(float(target) - float(mine)) <= tol
    rows.append([name, tr, 'yes' if deciding else 'no', target, mine if isinstance(mine, (int, str)) else round(float(mine), 4),
                 tol if kind != 'exact' else 'exact', 'pass' if ok else 'FAIL'])
    return ok


def share_tol(kt, ko, n):
    pbar = (kt + ko + 1) / (2 * n + 2)
    se = math.sqrt(pbar * (1 - pbar) / n)
    return 4 * math.sqrt(2) * se + 0.5 / n


def count_row(name, tr, deciding, kt, ko, n):
    tol = share_tol(kt, ko, n)
    ok = abs(kt / n - ko / n) <= tol
    rows.append([name, tr, 'yes' if deciding else 'no', '%d/%d' % (kt, n), '%d/%d' % (ko, n), round(tol * n, 2), 'pass' if ok else 'FAIL'])


call = {}
for n in ('ZL3b', 'IT2a'):
    t, c = T[n], C[n]
    add('paragraph lines', n, 1, t['lines'], c['paragraph_lines'], 0, 'exact')
    add('pages with a pair', n, 1, t['pages'], c['pages_with_pair'], 0, 'exact')
    add('turn pairs', n, 1, t['tp'], c['turn_pairs'], 0, 'exact')
    add('inner pairs', n, 1, t['ip'], c['inner_pairs'], 0, 'exact')
    add('turn repeats observed', n, 1, t['to'], c['turn_obs'], 0, 'exact')
    add('inner repeats observed', n, 1, t['io'], c['inner_obs'], 0, 'exact')
    seT = math.sqrt(c['turn_Var'] / 1000)
    seI = math.sqrt(c['inner_Var'] / 1000)
    add('E turn (exact; target is a 1000-draw mean)', n, 1, t['E_t'], c['turn_E'], round(4 * seT + 0.05, 3), 'tol')
    add('E inner', n, 1, t['E_i'], c['inner_E'], round(4 * seI + 0.05, 3), 'tol')
    rt, ri = seT / c['turn_E'], seI / c['inner_E']
    add('turn O/E', n, 1, t['OE_t'], c['turn_OE'], round(4 * c['turn_OE'] * rt + 0.005, 4), 'tol')
    add('inner O/E', n, 1, t['OE_i'], c['inner_OE'], round(4 * c['inner_OE'] * ri + 0.005, 4), 'tol')
    rR = math.hypot(rt, ri)
    add('R', n, 1, t['R'], c['R'], round(4 * c['R'] * rR + 0.005, 4), 'tol')
    sd_lo, sd_hi = c['R_lo_sd20'], c['R_hi_sd20']
    add('R lower bound', n, 1, t['lo'], c['R_lo'], round(4 * math.sqrt(2 * sd_lo ** 2 + (c['R_lo'] * rR) ** 2) + 0.005, 4), 'tol')
    add('R upper bound', n, 1, t['hi'], c['R_hi'], round(4 * math.sqrt(2 * sd_hi ** 2 + (c['R_hi'] * rR) ** 2) + 0.005, 4), 'tol')
    rate = c['turns_at_inner_rate']
    add('turn repeats at the inner rate', n, 1, t['rate'], rate, round(4 * rate * rR + 0.05, 3), 'tol')
    mine_loci = ['%s/%s %s' % tuple(x) for x in c['turn_repeats']]
    add('turn repeat loci', n, 0, ';'.join(LOCI[n]), ';'.join(mine_loci), 0, 'exact')
    for L in 'AB':
        d, tt = c['lang_' + L], t[L]
        add('R Currier %s' % L, n, 0, tt[0], d['R'], round(4 * d['R'] * rR * 2 + 0.005 + 4 * 0.0, 4), 'tol')
        add('R Currier %s lower' % L, n, 0, tt[1], d['lo'], round(0.1 + 0.005, 4), 'tol')
        add('R Currier %s upper' % L, n, 0, tt[2], d['hi'], round(4 * 0.05 + 0.005, 4), 'tol')
    add('R literal null', n, 0, t['lit'][0], c['R_literal'], round(4 * c['R_literal'] * rR * 2 + 0.005, 4), 'tol')
    add('R literal lower', n, 0, t['lit'][1], c['R_lit_lo'], round(4 * 0.03 + 0.005, 4), 'tol')
    add('R literal upper', n, 0, t['lit'][2], c['R_lit_hi'], round(4 * 0.06 + 0.005, 4), 'tol')
    add('plant size round(0.01 T)', n, 1, t['plant'], CT[n]['plant_k'], 0, 'exact')
    # controls
    pl = CT[n]['arms']['planted']
    pn = CT[n]['arms']['plain']
    k_pl = sum(1 for r in pl if fl(r['lo']) > 1)
    k_pn = sum(1 for r in pn if fl(r['lo']) > 1)
    count_row('Latin planted, lower bound above 1', n, 1, t['planted'], k_pl, 20)
    count_row('Latin plain, lower bound above 1', n, 1, t['plain'], k_pn, 20)
    count_row('Latin plain, interval includes 1 (issue bar)', n, 0, t['incl'], sum(1 for r in pn if fl(r['lo']) <= 1 <= fl(r['hi'])), 20)
    count_row('Latin plain, 0/0 as R=0, lower above 1', n, 0, 0, sum(1 for r in pn if fl(r['lo0']) > 1), 20)
    count_row('Latin plain, 0/0 as R=0, includes 1', n, 0, t['incl0'], sum(1 for r in pn if fl(r['lo0']) <= 1 <= fl(r['hi0'])), 20)
    fp = FC[n]['planted']
    k_fp = sum(1 for r in fp if fl(r['lo']) > 1)
    count_row('Forecast planted, lower bound above 1', n, 1, t['fore'], k_fp, 200)
    k_sh = sum(1 for r in FC[n]['shuf'] if fl(r['hi']) < 1.5)
    k_pf = sum(1 for r in FC[n]['plain'] if fl(r['hi']) < 1.5)
    count_row('Forecast R=1, shuffled manuscript, upper below 1.5', n, 0, t['shufF'], k_sh, 200)
    count_row('Forecast R=1, plain Latin, upper below 1.5', n, 0, t['plainF'], k_pf, 200)
    gates = dict(planted=k_pl >= 18, plain_amended=k_pn <= 2, forecast=k_fp >= 194)
    rows.append(['gate outcomes (planted>=18, plain<=2, forecast>=194)', n, 'yes', 'pass,pass,pass',
                 ','.join('pass' if g else 'FAIL' for g in gates.values()), 'exact',
                 'pass' if all(gates.values()) else 'FAIL'])
    call[n] = ('supported' if c['R_lo'] > 1 else 'refuted' if c['R_hi'] < 1.5 else 'mixed')
rows.append(['call (supported if lower>1 in both; refuted if upper<1.5 in both; else mixed)', 'both', 'yes', 'refuted',
             'ZL3b %s, IT2a %s -> %s' % (call['ZL3b'], call['IT2a'], 'refuted' if all(v == 'refuted' for v in call.values()) else 'other'),
             'exact', 'pass' if all(v == 'refuted' for v in call.values()) else 'FAIL'])

with open(outcsv, 'w', newline='') as f:
    w = csv.writer(f, lineterminator='\n')
    w.writerow(['row', 'transcription', 'deciding', 'target', 'mine', 'tolerance', 'result'])
    w.writerows(rows)
