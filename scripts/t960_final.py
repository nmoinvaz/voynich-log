"""T960: assemble the review. Runs the blind and reviewed recounts, then compares them with T941's
committed CSVs (read only after the recount) and writes checks.csv, unstated.csv.
usage: t960_final.py DL RESULTS_DIR   (RESULTS_DIR holds t941/ and receives t960/)"""
import sys, os, csv, io
from fractions import Fraction
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t960_recount as R

dl, res = sys.argv[1], sys.argv[2]
o = os.path.join(res, 't960')
stage = {}
for c in ('blind', 'reviewed'):
    sys.argv = ['x', dl, os.path.join(o, 'stage_' + c), '--conv', c]
    with open(os.devnull, 'w') as dn:
        old, sys.stdout = sys.stdout, dn
        R.main()
        sys.stdout = old
    stage[c] = list(csv.reader(open(os.path.join(o, 'stage_' + c, 'checks.csv'))))[1:]

rows = []
ZLN = 'dl/ivtff/ZL3b-n.txt'
fros = {'39': 5307, '40': 5308, '137': 5420, '138': 5421, '139': 5423, '140': 5424, '141': 5425, '142': 5427, '143': 5428, '144': 5429, '145': 5430}
for r in stage['blind']:
    if r[3] == 'FAIL':
        where = ';'.join(f'{ZLN}:{n}' for n in fros.values()) if r[0].startswith('coverage') else ''
        rows.append(['blind: ' + r[0], r[1], r[2], 'FAIL (unstated step)', where])
    else:
        rows.append(['blind: ' + r[0], r[1], r[2], r[3], ''])
for r in stage['reviewed']:
    rows.append(['reviewed: ' + r[0], r[1], r[2], r[3], r[4]])

# cross-check against T941's committed tables, per stratum and exact tails
t941 = os.path.join(res, 't941')
mine = {}
for r in csv.DictReader(open(os.path.join(o, 'stage_reviewed', 'strata.csv'))):
    mine[(r['page'], r['initial'])] = (int(r['bench']), int(r['plain']), int(r['mismatches']), int(r['bench_mismatches']))
theirs = {}
for r in csv.DictReader(open(os.path.join(t941, 'strata.csv'))):
    b, p, xb, xp = int(r['bench']), int(r['plain']), int(r['bench_mismatch']), int(r['plain_mismatch'])
    theirs[(r['page'], r['initial'])] = (b, p, xb + xp, xb)
diff = sorted(set(mine) ^ set(theirs)) + sorted(k for k in set(mine) & set(theirs) if mine[k] != theirs[k])
rows.append(['reviewed: per-stratum bench, plain, flags, X vs T941 strata.csv', f'{len(theirs)} strata', f'{len(mine)} strata, {len(diff)} differ', 'pass' if not diff else 'FAIL', ''])
tails = {r['arm']: (int(r['at_least_X']), int(r['total'])) for r in csv.DictReader(open(os.path.join(t941, 'tails.csv')))}
lang, Z = R.read_file(os.path.join(dl, 'ivtff', 'ZL3b-n.txt'), R.CONV['reviewed'])
_, I = R.read_file(os.path.join(dl, 'ivtff', 'IT2a-n.txt'), R.CONV['reviewed'])
cov, sites = R.compare(Z, I, lang, R.CONV['reviewed'])
for arm, lg in (('AB', None), ('A', 'A'), ('B', 'B')):
    t = R.tally(sites, lg)
    num, den = tails[arm]
    same = Fraction(num, den) == t['p']
    rows.append([f'reviewed: exact upper tail {arm} equals T941 tails.csv as a fraction', f'{num/den:.10f}', f"{float(t['p']):.10f}", 'pass' if same else 'FAIL', ''])
gate = list(csv.DictReader(open(os.path.join(t941, 'gate.csv'))))
dist, den = R.tally(sites)['dist'], R.tally(sites)['den']
size = R.upper(dist, den, 13)
pd, _ = R.convolve(R.tally(sites)['strata'], 3)
power = R.upper(pd, sum(pd.values()), 13)
rows.append(['reviewed: size and power to 12 digits vs gate.csv', f"{gate[0]['probability']} {gate[1]['probability']}", f'{float(size):.12f} {float(power):.12f}',
             'pass' if (f'{float(size):.12f}', f'{float(power):.12f}') == (gate[0]['probability'], gate[1]['probability']) else 'FAIL', ''])
with open(os.path.join(o, 'checks.csv'), 'w', newline='') as f:
    w = csv.writer(f, lineterminator='\n')
    w.writerow(['check', 'claimed', 'recount', 'result', 'where'])
    w.writerows(rows)
for fn in ('coverage.csv', 'strata.csv', 'tails.csv', 'sites.csv'):
    open(os.path.join(o, fn), 'wb').write(open(os.path.join(o, 'stage_reviewed', fn), 'rb').read())
nf = sum(1 for r in rows if r[0].startswith('reviewed') and r[3] == 'FAIL')
print('reviewed failures', nf, 'blind failures', sum(1 for r in rows if r[0].startswith('blind') and 'FAIL' in r[3]))
for r in rows:
    if 'FAIL' in r[3] or 'T941' in r[0] or 'gate.csv' in r[0]:
        print(*r, sep=' | ')
