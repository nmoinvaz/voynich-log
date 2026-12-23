"""T1463: compare own recount (run dir) with results/t413f/t413f.md under the tolerances in results/t1463/plan.md.

Usage: python3 -I -B t1463_checks.py <t413f.md> <run dir> <out checks.csv>
"""
import csv
import math
import re
import sys

MD, RUN, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
TD, OD = 5000, 50000
NAMES = {"Latin in the Voynich's lines": 'latin', 'Latin, p/f words fading through later heads': 'plant_.3/k',
         'Voynich ZL': 'ZL|kept', 'Voynich IT2a': 'IT2a|kept'}
CODE = {'latin': 'scripts/t413f_head_decline.py:62-66', 'plant_.3/k': 'scripts/t413f_head_decline.py:41-55',
        'ZL|kept': 'scripts/t328_gap_junction.py:12-28', 'IT2a|kept': 'scripts/t328_gap_junction.py:12-28'}

target = {}
sides_t = []
for line in open(MD, encoding='utf-8'):
    c = [x.strip() for x in line.strip().strip('|').split('|')]
    if len(c) == 7 and c[1] in 'AB' and c[0] in NAMES:
        target[(NAMES[c[0]], c[1])] = dict(pages=int(c[2]), K=int(c[3]), null=float(c[4]), p=float(c[5]),
                                          prof=[(x.split(' (')[0], x.split(' (')[1].rstrip(')')) if ' (' in x else ('-', '0')
                                                for x in c[6].split(' / ')])
    elif len(c) == 5 and c[0].startswith('Voynich') and c[2] in ('recto', 'verso'):
        sides_t.append((NAMES[c[0]], c[1], c[2], int(c[3]), c[4]))

own = {}
for r in csv.DictReader(open(RUN + '/code_counts.csv')):
    own[(r['cell'], r['layout'])] = r

rows = []


def add(deciding, cell, lay, item, tgt, mine, ok, where):
    rows.append([('deciding' if deciding else 'exploratory'), cell, lay, item, tgt, mine, 'PASS' if ok else 'FAIL',
                 '' if ok else where])


def pooled_p(ht, ho):
    return (ht + ho + 1) / (TD + OD + 2)


for (cell, lay), t in sorted(target.items()):
    o = own[(cell, lay)]
    dec = lay == 'A' or cell in ('latin', 'plant_.3/k')
    dec = lay == 'A'
    where = CODE[cell]
    add(dec, cell, lay, 'pages', t['pages'], o['pages'], int(o['pages']) == t['pages'], where)
    add(dec, cell, lay, 'K', t['K'], o['K'], int(o['K']) == t['K'], where)
    prof = o['share_by_place_0_1_2_3_4plus(n)'].split(' / ')
    for i, (ts, tn) in enumerate(t['prof']):
        ms, mn = (prof[i].split(' (')[0], prof[i].split(' (')[1].rstrip(')')) if ' (' in prof[i] else ('-', '0')
        add(dec, cell, lay, 'share place %d (n)' % i, '%s (%s)' % (ts, tn), '%s (%s)' % (ms, mn), (ts, tn) == (ms, mn), where)
    sd = float(o['null_sd'])
    se_t, se_o = sd / math.sqrt(TD), sd / math.sqrt(OD)
    tol = 4 * math.hypot(se_t, se_o) + .05
    nm = float(o['null_mean'])
    add(dec, cell, lay, 'null mean (tol %.2f; exact 0)' % tol, t['null'], '%.3f' % nm, abs(nm - t['null']) <= tol, where)
    pt, po = t['p'], float(o['p_fade'])
    ht, ho = round(pt * (TD + 1)) - 1, int(o['hits_le_K'])
    if min(pt, po) <= 1 / (OD + 1) * 1.0001 or max(pt, po) >= 1 or ht == 0:
        pb = pooled_p(ht, ho)
        se_t = math.sqrt(pb * (1 - pb) / TD)
        se_o = math.sqrt(pb * (1 - pb) / OD)
    else:
        se_t = math.sqrt(pt * (1 - pt) / TD)
        se_o = math.sqrt(po * (1 - po) / OD)
    tol = 4 * math.hypot(se_t, se_o) + .00005
    add(dec, cell, lay, 'p fade (tol %.4f)' % tol, '%.4f' % pt, '%.4f' % po, abs(pt - po) <= tol, where)

# control calls
for lay in 'AB':
    for cell, kind in (('latin', 'pass: p > .05'), ('plant_.3/k', 'pass: p <= .01')):
        t, o = target[(cell, lay)]['p'], float(own[(cell, lay)]['p_fade'])
        f = (lambda p: p > .05) if cell == 'latin' else (lambda p: p <= .01)
        add(lay == 'A', cell, lay, 'control call (%s)' % kind, 'pass' if f(t) else 'fail', 'pass' if f(o) else 'fail',
            f(t) == f(o), 'scripts/t413f_head_decline.py:81-82')
for lay in 'AB':
    ts = [target[(c, lay)]['p'] for c in ('latin', 'plant_.3/k')]
    os_ = [float(own[(c, lay)]['p_fade']) for c in ('latin', 'plant_.3/k')]
    tcall = 'control-failed' if not (ts[0] > .05 and ts[1] <= .01) else 'ok'
    ocall = 'control-failed' if not (os_[0] > .05 and os_[1] <= .01) else 'ok'
    add(lay == 'A', 'overall', lay, 'layout call', tcall, ocall, tcall == ocall, 'scripts/t413f_head_decline.py:88-91')

# sides
for cell, lay, side, n, share in sides_t:
    o = own[(cell, lay)]
    on, osh = [x.strip() for x in o['recto(n,share)' if side == 'recto' else 'verso(n,share)'].split(',')]
    add(False, cell, lay, 'page head %s (pages, share)' % side, '%d, %s' % (n, share), '%s, %s' % (on, osh),
        (str(n), share) == (on, osh), 'scripts/t413f_head_decline.py:83-86')

with open(OUT, 'w', newline='') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(['role', 'cell', 'layout', 'check', 'target', 'own', 'result', 'failing_case'])
    w.writerows(rows)
tot = len(rows)
bad = [r for r in rows if r[6] == 'FAIL']
dec = [r for r in rows if r[0] == 'deciding']
print('rows', tot, 'deciding', len(dec), 'deciding fails', sum(r[6] == 'FAIL' for r in dec), 'all fails', len(bad))
for r in bad:
    print(r)
