"""T1300: compare the recounts with t623.md and F696 and write checks.csv.
usage: t1300_checks.py T623_MD STAGE1_CSV STAGE2_CSV PCHECK_MD CONTROLS_MD OUT_CSV"""
import sys, csv, math

t623, s1, s2, pchk, ctl, out = sys.argv[1:7]
COLS = 'matched eligible full same first last both change p'.split()
QTY = {'full': 3, 'same': 4, 'first': 5, 'last': 6, 'both': 7, 'change': 8}


def read_t623():
    rows = {}
    for n, line in enumerate(open(t623, encoding='utf-8'), 1):
        c = [x.strip() for x in line.strip().strip('|').split('|')]
        if len(c) == 10 and c[0] in ('ZL', 'IT2a'):
            m, e = c[2].split('/')
            rows[(c[0], c[1])] = dict(line=n, matched=int(m), eligible=int(e), p=float(c[9]),
                                      **{k: float(c[i]) for k, i in QTY.items()})
    return rows


def read_mine(fn):
    d = {}
    for r in csv.DictReader(open(fn)):
        d[(r['reading'], r['group'])] = {k: float(r[k]) for k in ('matched', 'eligible', 'full', 'same', 'first', 'last', 'both', 'change', 'p', 'se_same', 'se_both')}
    return d


T, A, B = read_t623(), read_mine(s1), read_mine(s2)
DEC = {('ZL', 'Pharmacy'), ('IT2a', 'Pharmacy'), ('ZL', 'Bath'), ('IT2a', 'Bath')}
rows = []


def add(stage, key, qty, theirs, mine, tol, ok, line, deciding):
    rows.append([stage, key[0], key[1], qty, theirs, mine, tol, 'yes' if deciding else 'no',
                 'pass' if ok else 'FAIL', 't623.md:%d' % line])


for stage, M in (('stage2 reviewed conventions', B), ('stage1 blind conventions', A)):
    for key, t in T.items():
        m = M[key]
        dec = key in DEC
        for q in ('matched', 'eligible'):
            add(stage, key, q, int(t[q]), int(m[q]), 'exact', int(t[q]) == int(m[q]), t['line'], dec)
        for q in QTY:
            se = m['se_both'] if q in ('both', 'change') else m['se_same']
            ok = abs(round(m[q], 2) - t[q]) < 1e-9
            add(stage, key, q, '%.2f' % t[q], '%.2f' % m[q], 'exact 2 dp (se over 20 seeds %.2f)' % se, ok, t['line'], dec)
        se = math.sqrt(m['p'] * (1 - m['p']) / 4999)
        ok = abs(m['p'] - t['p']) <= 3 * se
        add(stage, key, 'lower p', '%.4f' % t['p'], '%.4f' % m['p'], '3 MC SE = %.4f' % (3 * se), ok, t['line'], dec)

for stage, M in (('stage2 reviewed conventions', B), ('stage1 blind conventions', A)):
    chg = [M[k]['change'] for k in T]
    lo, hi = min(chg), max(chg)
    ok = abs(round(lo, 2) - 2.15) < 1e-9 and abs(round(hi, 2) - 15.08) < 1e-9
    rows.append([stage, 'all', 'all', 'range of Change, pp (prose "+2 to +15")', '2.15 to 15.08', '%.2f to %.2f' % (lo, hi), 'exact 2 dp', 'yes', 'pass' if ok else 'FAIL', 't623.md:13-22'])

# cutoff calls, both p sources
for key, cut in ((('ZL', 'Pharmacy'), .01), (('IT2a', 'Pharmacy'), .01), (('ZL', 'Bath'), .01), (('IT2a', 'Bath'), .01)):
    for stage, M in (('stage2 reviewed conventions', B), ('stage1 blind conventions', A)):
        ok = (M[key]['p'] <= cut) == (T[key]['p'] <= cut) and (M[key]['both'] <= -5) == (T[key]['both'] <= -5)
        rows.append([stage, key[0], key[1], 'calls: p <= .01 and both <= -5 pp', 'p<=.01 %s; both<=-5 %s' % (T[key]['p'] <= cut, T[key]['both'] <= -5),
                     'p<=.01 %s; both<=-5 %s' % (M[key]['p'] <= cut, M[key]['both'] <= -5), 'same side', 'yes', 'pass' if ok else 'FAIL', 't623.md:%d' % T[key]['line']])

# verdict word from the plan's rule applied to my stage 2 numbers
prim = [B[('ZL', 'Pharmacy')], B[('IT2a', 'Pharmacy')]]
resid = all(r['both'] <= -5 and r['p'] <= .01 for r in prim)
atten = all(r['same'] <= -5 and abs(r['both']) < 3 and abs(r['both']) <= abs(r['same']) / 2 for r in prim)
word = 'Residual herbal preference.' if resid else 'Attenuation to near zero.' if atten else 'Undecided.'
rows.append(['stage2 reviewed conventions', 'both', 'Pharmacy', 'verdict word by the plan rule', 'Undecided.', word, 'same word', 'yes', 'pass' if word == 'Undecided.' else 'FAIL', 't623.md:24'])

# controls recorded by the stage 2 run
txt = open(ctl, encoding='utf-8').read()
rows.append(['stage2 reviewed conventions', '-', '-', 'synthetic controls', 'band <= -.2, adjusted 0, plant -.20 within 1e-9, p <= .01', 'controls ok: True' if 'controls ok: True' in txt else 'not ok', 'plan rule', 'yes', 'pass' if 'controls ok: True' in txt else 'FAIL', 't623.md:7'])

# 100,000-draw p
for line in open(pchk, encoding='utf-8'):
    c = [x.strip() for x in line.strip().strip('|').split('|')]
    if len(c) == 7 and c[0] in ('ZL', 'IT2a'):
        z = float(c[5])
        rows.append(['exploratory 100,000 draws', c[0], c[1], 'T623 p vs p from 100,000 draws', c[4], c[2], '|z| <= 3', 'no', 'pass' if abs(z) <= 3 else 'FAIL', 't623.md:%d' % T[(c[0], c[1])]['line']])

with open(out, 'w', newline='') as f:
    w = csv.writer(f, lineterminator='\n')
    w.writerow('stage reading group quantity t623_value t1300_value tolerance deciding result location'.split())
    w.writerows(rows)
for st in ('stage2 reviewed conventions', 'stage1 blind conventions'):
    sub = [r for r in rows if r[0] == st]
    print(st, len(sub), 'checks', sum(r[8] == 'FAIL' for r in sub), 'fail', sum(r[8] == 'FAIL' and r[7] == 'yes' for r in sub), 'deciding fail')
