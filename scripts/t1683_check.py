"""Build blind.csv and checks.csv from a run folder. python3 -I -B scripts/t1683_check.py <rundir> <outdir>"""
import csv, json, math, statistics as st, sys
from statistics import NormalDist

run, out = sys.argv[1], sys.argv[2]
R = json.load(open(run + '/real.json'))
C = {a: json.load(open('%s/control_%s.json' % (run, a))) for a in ('planted', 'equal')}
rows = []


def iv_tol(lo, hi):
    s = (hi - lo) / 3.92
    se = math.sqrt(.025 * .975 / 1000) / (.0584 / s)
    return 4 * math.sqrt(2) * se + .00005


def exact(i, dec, tgt, own, what, fmt='%+.4f'):
    ok = round(own, 4) == tgt if isinstance(tgt, float) else own == tgt
    rows.append([i, dec, what, tgt, fmt % own if isinstance(tgt, float) else own, 'exact', 'pass' if ok else 'fail'])


def interval(i, dec, tl, th, ol, oh, what):
    t = iv_tol(tl, th)
    for nm, tg, ow in (('lo', tl, ol), ('hi', th, oh)):
        rows.append(['%s.%s' % (i, nm), dec, what + ' ' + nm, '%+.4f' % tg, '%+.4f' % ow, '%.4f' % t, 'pass' if abs(tg - ow) <= t else 'fail'])


a = R['rows']['all']['all']
exact('pages.r', 'deciding', 88, R['pages']['r'], 'pages rectos')
exact('pages.v', 'deciding', 85, R['pages']['v'], 'pages versos')
exact('lines.r', 'deciding', 1789, R['lines']['r'], 'lines rectos')
exact('lines.v', 'deciding', 1615, R['lines']['v'], 'lines versos')
for g, n in (('ch', 15), ('o', 22), ('t', 24)):
    exact('twins.' + g, 'deciding', n, R['twins'][g], 'twin pairs ' + g)
T = {'all': {'ch': (.0451, .0574, .0122, -.0225, .0489), 'o': (.0535, .0155, -.0380, -.0695, -.0066), 't': (.0401, .0451, .0050, -.0369, .0424), 'all': (None, None, -.0090, -.0286, .0079)},
     'A': {'ch': (-.0099, .0466, .0565, -.0042, .1181), 'o': (.0455, .0604, .0150, -.0770, .0816), 't': (.0220, .0531, .0311, -.0564, .1001), 'all': (None, None, .0325, -.0107, .0664)},
     'B': {'ch': (.0647, .0601, -.0047, -.0450, .0387), 'o': (.0567, .0122, -.0445, -.0784, -.0141), 't': (.0422, .0456, .0035, -.0424, .0456), 'all': (None, None, -.0168, -.0369, .0035)}}
for grp in ('all', 'A', 'B'):
    for g in ('ch', 'o', 't', 'all'):
        r = R['rows'][grp][g]
        tr, tv, td, tl, th = T[grp][g]
        key = '%s.%s' % (grp, g)
        dec = 'deciding' if grp == 'all' and g in ('o', 'all') else 'checked'
        if tr is not None:
            exact(key + '.Dr', 'checked', tr, r['Dr'], 'D rectos ' + key)
            exact(key + '.Dv', 'checked', tv, r['Dv'], 'D versos ' + key)
        exact(key + '.diff', dec, td, r['diff'], 'difference ' + key)
        interval(key, dec, tl, th, r['lo'], r['hi'], 'interval ' + key)


def cnt(i, dec, own, what):
    pbar = (20 + own + 1) / 42
    se = 20 * math.sqrt(pbar * (1 - pbar) / 20)
    tol = 4 * math.sqrt(2) * se + .5
    rows.append([i, dec, what, 20, own, '%.2f' % tol, 'pass' if abs(20 - own) <= tol else 'fail'])


cnt('arm.planted', 'deciding', C['planted']['excl0'], 'planted copies with interval excluding 0')
cnt('arm.equal', 'deciding', C['equal']['incl0'], 'equal copies with interval including 0')
rows.append(['gate.planted', 'deciding', 'own gate, planted >= 18 of 20', 'met', 'met' if C['planted']['excl0'] >= 18 else 'missed', 'bar 18', 'pass' if C['planted']['excl0'] >= 18 else 'fail'])
rows.append(['gate.equal', 'deciding', 'own gate, equal >= 18 of 20', 'met', 'met' if C['equal']['incl0'] >= 18 else 'missed', 'bar 18', 'pass' if C['equal']['incl0'] >= 18 else 'fail'])
call = 'refuted' if (a['lo'] <= 0 <= a['hi'] and a['lo'] >= -.03 and a['hi'] <= .03) else ('supported' if (a['lo'] > 0 or a['hi'] < 0) else 'mixed')
rows.append(['call', 'deciding', 'GC2a call under the plan', 'refuted', call, 'rule', 'pass' if call == 'refuted' else 'fail'])
for arm, tm, sd, thw in (('planted', .0435, .0108, .0190), ('equal', .0002, .0071, .0192)):
    c = C[arm]['copies']
    md = st.mean(x['diff'] for x in c)
    tol = 4 * math.sqrt(2) * sd / math.sqrt(20) + .00005
    rows.append(['mean.' + arm, 'checked', 'mean difference ' + arm, '%+.4f' % tm, '%+.4f' % md, '%.4f' % tol, 'pass' if abs(md - tm) <= tol else 'fail'])
    hw = st.mean((x['hi'] - x['lo']) / 2 for x in c)
    rows.append(['hw.' + arm, 'checked', 'mean half width ' + arm, '%.4f' % thw, '%.4f' % hw, 'not judged', 'info'])
z = NormalDist()
rows.append(['forecast.planted', 'checked', 'forecast planted', .985, round(z.cdf((.04 - .019) / (.019 / 1.96)), 3), 'formula', 'pass' if round(z.cdf((.04 - .019) / (.019 / 1.96)), 3) == .985 else 'fail'])
f = round(z.cdf(.019 / .0071) - z.cdf(-.019 / .0071), 3)
rows.append(['forecast.equal', 'checked', 'forecast equal', .993, f, 'formula', 'pass' if f == .993 else 'fail'])
sdeq = st.stdev(x['diff'] for x in C['equal']['copies'])
rows.append(['sd.equal', 'checked', 'SD of equal copies (T1634: .0071)', .0071, '%.4f' % sdeq, 'not judged', 'info'])
with open(out, 'w', newline='') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(['id', 'role', 'value', 'target', 'own', 'tolerance', 'result'])
    w.writerows(rows)
fails = [r for r in rows if r[-1] == 'fail']
print(len(rows), 'rows', len(fails), 'fail')
for r in fails:
    print(r)
