"""T1684: merge null and control parts, compare with T1631's printed values. Usage: t1684_report.py OUT"""
import sys, json, glob, math, csv, os

OUT = sys.argv[1]
C = ['ch/sh', 'o/qo', 't/k']
TG = {  # target (T1631 README), printed
    'pairs': {'ch/sh': 1386, 'o/qo': 2090, 't/k': 1659, 'pooled': 5135},
    'share': {'ch/sh': .5534, 'o/qo': .5746, 't/k': .5949, 'pooled': .5755},
    'null': {'ch/sh': .5450, 'o/qo': .5543, 't/k': .5904, 'pooled': .5634},
    'excess': {'ch/sh': .0084, 'o/qo': .0204, 't/k': .0045, 'pooled': .0121},
    'p': {'ch/sh': .272, 'o/qo': .035, 't/k': .362, 'pooled': .0518},
}
TG2 = {'pairs': {'ch/sh': 1004, 'o/qo': 1532, 't/k': 1187, 'pooled': 3723},
       'excess': {'ch/sh': .0168, 'o/qo': .0428, 't/k': -.0105, 'pooled': .0189},
       'p': {'ch/sh': .149, 'o/qo': .0006, 't/k': .763, 'pooled': .0127}}
NT = 10000
SD_T = .0074


def load_null(off):
    R = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(OUT, 'null_off%d_*.json' % off)))]
    n = sum(r['n'] for r in R)
    d = {'n': n, 'parts': len(R)}
    s = sum(r['null_sum'] for r in R) / n
    ss = sum(r['null_ss'] for r in R) / n
    d['pooled'] = {'pairs': R[0]['pairs'], 'agree': R[0]['agree'], 'share': R[0]['share'], 'null': s, 'sd': math.sqrt(ss - s * s),
                   'hits': sum(r['hits'] for r in R)}
    return R, n, d


def per_class(off):
    R, n, d = load_null(off)
    obs = json.load(open(os.path.join(OUT, 'obs_hashseed0.json')))['off%d_upperany0_exact1' % off]['obs']['by_class']
    rows = {'pooled': d['pooled']}
    for i, c in enumerate(C):
        p = obs[c]['pairs']; a = obs[c]['agree']
        rows[c] = {'pairs': p, 'agree': a, 'share': a / p, 'null': sum(r['csum'][i] for r in R) / n,
                   'hits': sum(r['chits'][i] for r in R)}
    for k, v in rows.items():
        v['excess'] = v['share'] - v['null']
        v['p'] = (1 + v['hits']) / (n + 1)
        v['se_p'] = math.sqrt(v['p'] * (1 - v['p']) / n)
    return rows, n, d


def r4(x, nd):
    return round(x + 0.0, nd)


def tol_draw(se_t, se_o, last):
    return 4 * math.sqrt(se_t ** 2 + se_o ** 2) + last / 2


rows = []   # blind rows: row, target, own, tolerance, pass, deciding


def add(name, target, own, tol, deciding, kind='draw', note=''):
    if kind == 'exact':
        ok = (target == own)
        tol_s = 'exact'
    else:
        ok = abs(own - target) <= tol
        tol_s = '%.5f' % tol
    rows.append([name, target, own, tol_s, 'pass' if ok else 'fail', 'yes' if deciding else 'no', note])


cl, n1, d1 = per_class(1)
P = cl['pooled']
sd = d1['pooled']['sd']
add('twin pairs ch/sh', 18, json.load(open(os.path.join(OUT, 'twins_stats.json')))['twin_pairs']['ch/sh'], 0, True, 'exact')
add('twin pairs o/qo', 23, json.load(open(os.path.join(OUT, 'twins_stats.json')))['twin_pairs']['o/qo'], 0, True, 'exact')
add('twin pairs t/k', 22, json.load(open(os.path.join(OUT, 'twins_stats.json')))['twin_pairs']['t/k'], 0, True, 'exact')
for k in ['ch/sh', 'o/qo', 't/k', 'pooled']:
    add('vertical pairs ' + k, TG['pairs'][k], cl[k]['pairs'], 0, k == 'pooled', 'exact', 'exact counts')
    add('share ' + k, TG['share'][k], r4(cl[k]['share'], 4), 0, k == 'pooled', 'exact', 'printed digits')
for k in ['pooled', 'ch/sh', 'o/qo', 't/k']:
    dec = k == 'pooled'
    se_o = (sd if k == 'pooled' else .0074) / math.sqrt(n1)
    add('null mean ' + k, TG['null'][k], r4(cl[k]['null'], 4), tol_draw(SD_T / math.sqrt(NT), se_o, .0001), dec, 'draw', 'own n=%d draws' % n1)
    add('excess ' + k, TG['excess'][k], r4(cl[k]['excess'], 4), tol_draw(SD_T / math.sqrt(NT), se_o, .0001), dec, 'draw')
    pt = TG['p'][k]
    last = .0001 if k == 'pooled' else .001
    add('p ' + k, pt, r4(cl[k]['p'], 4 if k == 'pooled' else 3), tol_draw(math.sqrt(pt * (1 - pt) / NT), cl[k]['se_p'], last), dec, 'draw',
        'own SE %.5f' % cl[k]['se_p'])

# call
p_own = P['p']; se_own = P['se_p']
call_own = 'refuted' if (p_own > .05 or P['excess'] <= 0) else ('supported' if p_own < .01 else 'mixed')
add('call (IT2a pooled)', 'refuted', call_own, 0, True, 'exact', 'own p %.4f +- %.4f (1 SE); .05 is %.1f SE away' % (p_own, se_own, (.05 - p_own) / se_own))

# offset 2
cl2, n2, d2 = per_class(2)
for k in ['ch/sh', 'o/qo', 't/k', 'pooled']:
    add('offset2 pairs ' + k, TG2['pairs'][k], cl2[k]['pairs'], 0, False, 'exact')
    pt = TG2['p'][k]
    se_o = .0074 / math.sqrt(n2) if k != 'pooled' else d2['pooled']['sd'] / math.sqrt(n2)
    add('offset2 excess ' + k, TG2['excess'][k], r4(cl2[k]['excess'], 4), tol_draw(SD_T / math.sqrt(NT), se_o, .0001), False, 'draw', 'own n=%d draws' % n2)
    add('offset2 p ' + k, pt, r4(cl2[k]['p'], 4), tol_draw(math.sqrt(pt * (1 - pt) / NT), cl2[k]['se_p'], .001 if k != 'pooled' else .0001), False, 'draw')

# control
ctl = []
for f in sorted(glob.glob(os.path.join(OUT, 'control_part*.json'))):
    ctl += json.load(open(f))
ctl.sort(key=lambda r: r['copy'])
stats = {}
for arm in ('planted', 'unplanted'):
    x = [r for r in ctl if r['arm'] == arm]
    e = [r['excess'] for r in x]
    m = sum(e) / len(e)
    s = math.sqrt(sum((v - m) ** 2 for v in e) / (len(e) - 1))
    stats[arm] = {'n': len(x), 'passes': sum(r['pass'] for r in x), 'mean_excess': m, 'sd': s}
for arm, tgt, tm in (('planted', 20, .0465), ('unplanted', 0, -.0015)):
    st = stats[arm]
    pbar = (tgt + st['passes'] + 1) / (20 + 20 + 2)
    se = math.sqrt(pbar * (1 - pbar) / 20)
    tol = 4 * math.sqrt(2) * se * 20 + .5
    add('control %s passes (of 20)' % arm, tgt, st['passes'], tol, True, 'draw', 'pooled SE %.4f; tolerance in counts' % se)
    gate = st['passes'] >= 18 if arm == 'planted' else st['passes'] <= 1
    add('control %s gate met' % arm, 'yes', 'yes' if gate else 'no', 0, True, 'exact')
    se_m = st['sd'] / math.sqrt(20)
    add('control %s mean excess' % arm, tm, r4(st['mean_excess'], 4), tol_draw(se_m, se_m, .0001), False, 'draw', 'own SD %.4f' % st['sd'])

RB = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(OUT, 'nullB_off1_*.json')))]
nb = sum(r['n'] for r in RB)
hb = sum(r['hits'] for r in RB)
mb = sum(r['null_sum'] for r in RB) / nb
shb = RB[0]['share']
varB = {'draws': nb, 'hits': hb, 'p': (1 + hb) / (nb + 1), 'se_p': math.sqrt(((1 + hb) / (nb + 1)) * (1 - (1 + hb) / (nb + 1)) / nb),
        'null': mb, 'share': shb, 'excess': shb - mb, 'lower_lines': RB[0]['lower_lines'], 'pairs': RB[0]['pairs']}
seB = SD_T / math.sqrt(nb)
add('[B, added after counts] null mean pooled', TG['null']['pooled'], r4(mb, 4), tol_draw(SD_T / math.sqrt(NT), seB, .0001), True, 'draw', 'reading B, own n=%d draws' % nb)
add('[B, added after counts] excess pooled', TG['excess']['pooled'], r4(shb - mb, 4), tol_draw(SD_T / math.sqrt(NT), seB, .0001), True, 'draw', 'reading B')
add('[B, added after counts] p pooled', TG['p']['pooled'], r4((1 + hb) / (nb + 1), 4),
    tol_draw(math.sqrt(.0518 * .9482 / NT), math.sqrt(((1 + hb) / (nb + 1)) * (1 - (1 + hb) / (nb + 1)) / nb), .0001), True, 'draw', 'reading B')
pB = (1 + hb) / (nb + 1)
callB = 'refuted' if (pB > .05 or shb - mb <= 0) else ('supported' if pB < .01 else 'mixed')
add('[B, added after counts] call', 'refuted', callB, 0, True, 'exact', 'reading B, own p %.4f, .05 is %.1f SE away' % (pB, (pB - .05) / math.sqrt(pB * (1 - pB) / nb)))
with open(os.path.join(OUT, 'variantB.json'), 'w') as f:
    json.dump(varB, f, sort_keys=True, indent=1)
print('variant B', json.dumps(varB, sort_keys=True))
with open(os.path.join(OUT, 'blind.csv'), 'w', newline='') as f:
    w = csv.writer(f, lineterminator='\n')
    w.writerow(['row', 'target', 'own', 'tolerance', 'result', 'deciding', 'note'])
    w.writerows(rows)

summary = {'null_draws_offset1': n1, 'pooled': {k: (round(v, 6) if isinstance(v, float) else v) for k, v in P.items()},
           'classes': {c: {k: (round(v, 6) if isinstance(v, float) else v) for k, v in cl[c].items()} for c in C},
           'null_sd_pooled': sd, 'control': stats, 'offset2': {c: {k: (round(v, 6) if isinstance(v, float) else v) for k, v in cl2[c].items()} for c in C + ['pooled']},
           'null_draws_offset2': n2}
with open(os.path.join(OUT, 'summary.json'), 'w') as f:
    json.dump(summary, f, sort_keys=True, indent=1)
for r in rows:
    print(' | '.join(str(x) for x in r))
print(json.dumps(summary['pooled']))
