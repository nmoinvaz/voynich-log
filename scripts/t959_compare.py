"""T959 stage 2: compare t959 recount with T939's published CSVs (read after the recount). Usage: t959_compare.py DATA_IVTFF OUTDIR T939DIR"""
import csv, json, os, re, sys
from fractions import Fraction
from math import comb
data, out, ref = sys.argv[1:4]
R = json.load(open(os.path.join(out, 'recount.json')))
rows = []   # check, status, detail
def add(check, ok, detail, where=''):
    rows.append((check, 'pass' if ok else 'FAIL', detail, where))
def rd(p): return list(csv.DictReader(open(p, encoding='utf-8')))
for rdn, tag in (('ZL3b-n', 'ZL3b'), ('IT2a-n', 'IT2a')):
    mine = {}
    for s in rd(os.path.join(out, f'sheets_{tag}.csv')):
        mine[(s['Q'], s['B'])] = (tuple(x[:-1] for x in s['leaves'].split()), int(s['R']), int(s['V']))
    theirs = {}
    for s in rd(os.path.join(ref, 'sheets.csv')):
        if s['reading'] == tag:
            theirs[(s['quire'], s['sheet'])] = (tuple(s['leaves'].split()), int(s['recto']), int(s['verso']))
    add(f'{tag} sheet keys equal', set(mine) == set(theirs), f'{len(mine)} vs {len(theirs)}')
    bad = [k for k in mine if k in theirs and mine[k] != theirs[k]]
    add(f'{tag} sheet leaves and R,V equal', not bad, f'{len(mine)-len(bad)}/{len(mine)} equal')
    for k in bad:
        add(f'{tag} sheet {k} differs', False, f'mine {mine[k]} theirs {theirs[k]}', f'{data}/{rdn}.txt')
    sg = lambda r, v: 'recto' if r > v else ('verso' if v > r else 'tie')
    ties = sorted(k for k, v in mine.items() if v[1] == v[2])
    add(f'{tag} tie list ({len(ties)})', len(ties) == 7 and all(theirs.get(k, (0, 0, 1))[1] == theirs[k][2] for k in ties),
        ' '.join(f'{q}{b}' for q, b in ties))
    sc = [r for r in rd(os.path.join(ref, 'score.csv')) if r['reading'] == tag][0]
    X, n = R[rdn]['X'], R[rdn]['untied']
    add(f'{tag} X, verso, ties', (X, n - X, R[rdn]['ties']) == (int(sc['recto_wins']), int(sc['verso_wins']), int(sc['tied'])), f'{X}/{n-X}/{R[rdn]["ties"]}')
    add(f'{tag} p exact fraction', (R[rdn]['p_exact'] == f"{sc['numerator']}/{sc['denominator']}"), R[rdn]['p_exact'])
    add(f'{tag} p two-sided .3368', round(R[rdn]['p'], 4) == 0.3368, f"{R[rdn]['p']:.6f}")
    inv = [r for r in rd(os.path.join(ref, 'inventory.csv')) if r['reading'] == tag][0]
    hk = 'key=tuple(Q,B); ids=f1'
    add(f'{tag} pilot hash (key=(Q,B), ids without r)', R[rdn]['hashes'][hk] == inv['sha256'], R[rdn]['hashes'][hk])
    # leaf tags and counts
    ml = {l['leaf'][:-1]: l for l in rd(os.path.join(out, f'leaves_{tag}.csv'))}
    tl = {l['leaf']: l for l in rd(os.path.join(ref, 'leaves.csv')) if l['reading'] == tag}
    ok = set(ml) == set(tl)
    add(f'{tag} leaf set (81)', ok and len(ml) == 81, f'{len(ml)} vs {len(tl)}; only mine {sorted(set(ml)-set(tl))} only theirs {sorted(set(tl)-set(ml))}')
    d = [k for k in ml if k in tl and (ml[k]['H'], ml[k]['L'], ml[k]['I'], ml[k]['R'], ml[k]['V']) != (tl[k]['hand'], tl[k]['language'], tl[k]['illustration'], tl[k]['recto'], tl[k]['verso'])]
    add(f'{tag} leaf H,L,I,R,V', not d, f'{len(ml)-len(d)} equal')
    for k in d:
        add(f'{tag} leaf {k} differs', False, f'mine {ml[k]} theirs {tl[k]}', f"{data}/{rdn}.txt:{ml[k]['header_line']}")
    ex_m = {e['recto'][:-1]: e['reason'] for e in rd(os.path.join(out, f'excluded_{tag}.csv')) if e['reason'] != 'no matching v'}
    ex_t = {e['leaf']: e['reason'] for e in rd(os.path.join(ref, 'excluded.csv')) if e['reading'] == tag}
    same = set(ex_m) == set(ex_t)
    add(f'{tag} excluded candidate set (auxiliary, outside the rule)', same, f'{len(ex_m)} vs {len(ex_t)}; only mine {sorted(set(ex_m)-set(ex_t))} only theirs {sorted(set(ex_t)-set(ex_m))}')
    if not same:
        for k in sorted(set(ex_t) - set(ex_m)):
            ln = next(i for i, x in enumerate(open(os.path.join(data, rdn + '.txt'), encoding='utf-8'), 1) if x.startswith(f'<{k}r>'))
            rows[-1] = (rows[-1][0], 'aux-diff', rows[-1][2] + f'; T939 lists {k} as {ex_t[k]}, here {k}r has no {k}v header', f'{data}/{rdn}.txt:{ln}')
    # scan: P-typed loci outside the symbol set [@+*=&-] or with ';' on ordinary pages
    odd = 0
    for x in open(os.path.join(data, rdn + '.txt'), encoding='utf-8'):
        m = re.match(r'^<f\d+[rv][.]\d+([,;])([^>]*)>', x)
        if m and 'P' in m.group(2) and not (m.group(1) == ',' and re.fullmatch(r'[@+*=&-]P\w', m.group(2))): odd += 1
    add(f'{tag} P loci outside the convention [@+*=&-]P\\w on ordinary pages', odd == 0, f'{odd} lines')
# gate probabilities and totals
g = [r for r in rd(os.path.join(ref, 'gate.csv'))]
P = R['power']
add('false-call probability .02370', abs(P['size'] - float(g[0]['probability'])) < 1e-9 and round(P['size'], 5) == 0.02370, f"{P['size']:.12f}; X<=12 or X>=27")
add('4:1 power recto .96450', round(P['recto_power'], 5) == 0.96450 and abs(P['recto_power'] - float(g[1]['probability'])) < 1e-9, f"{P['recto_power']:.12f}")
add('4:1 power verso .96450', round(P['verso_power'], 5) == 0.96450 and abs(P['verso_power'] - float(g[2]['probability'])) < 1e-9, f"{P['verso_power']:.12f}")
add('power to 2 decimals (.96)', round(P['recto_power'], 2) == 0.96 and round(P['verso_power'], 2) == 0.96, f"{P['recto_power']:.4f}")
# DP cross-check of binomial route
n = 39; pmf = [Fraction(1)]
for _ in range(n): pmf = [(pmf[i] if i < len(pmf) else Fraction(0)) / 2 + (pmf[i-1] if i >= 1 else Fraction(0)) / 2 for i in range(len(pmf) + 1)]
pdp = min(Fraction(1), 2 * min(sum(pmf[:24]), sum(pmf[23:])))
add('p by convolution route equals comb route', f'{pdp.numerator}/{pdp.denominator}' == R['ZL3b-n']['p_exact'], f'{float(pdp):.6f}')
# T939 README: sheet T/4 sums and the f106r record
sh = {tag: rd(os.path.join(out, f'sheets_{tag}.csv')) for tag in ('ZL3b', 'IT2a')}
for tag, (a, b) in (('ZL3b', (98, 96)), ('IT2a', (97, 96))):
    s = [x for x in sh[tag] if x['Q'] == 'T' and x['B'] == '4'][0]
    add(f'{tag} T/4 totals {a}/{b}', (int(s['R']), int(s['V'])) == (a, b), f"{s['R']}/{s['V']} leaves {s['leaves']}")
l_z = [l for l in rd(os.path.join(out, 'leaves_ZL3b.csv')) if l['leaf'] == 'f106r'][0]
l_i = [l for l in rd(os.path.join(out, 'leaves_IT2a.csv')) if l['leaf'] == 'f106r'][0]
add('f106r 47 (ZL3b) vs 46 (IT2a)', (l_z['R'], l_i['R']) == ('47', '46'), f"{l_z['R']}/{l_i['R']}")
z = open(os.path.join(data, 'ZL3b-n.txt'), encoding='utf-8').read().splitlines()
i = [x for x in z if x.startswith('<f106r.29,')]
add('f106r.29 present in ZL3b, absent in IT2a', len(i) == 1 and not any(x.startswith('<f106r.29,') for x in open(os.path.join(data, 'IT2a-n.txt'), encoding='utf-8')), 'ZL3b-n.txt:7174')
with open(os.path.join(out, 'checks.csv'), 'w', newline='') as f:
    w = csv.writer(f, lineterminator='\n'); w.writerow(['check', 'status', 'detail', 'file_line_if_failing'])
    for r in rows: w.writerow(r)
for r in rows: print(*r, sep=' | ')
print('FAILS', sum(r[1] == 'FAIL' for r in rows))
