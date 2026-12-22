"""T945: compare the recount with T928's README. Usage: t945_checks.py RESULTS_DIR"""
import sys, json, csv
out = sys.argv[1]
R = {c: json.load(open(f'{out}/run1/recount_{c}.json')) for c in ('ZL3b-A', 'ZL3b-B', 'IT2a-A', 'IT2a-B')}
S = {r['cell']: r for r in csv.DictReader(open(f'{out}/order_sorted.csv'))}
TOL = .005
# T928 README table, lines 11-14 (X_common, X_rare, L, p_low, Bible min) and line 16 (right L)
T = {'IT2a-B': (-.144, -.023, -.121, .001, .057, 11, -.117), 'ZL3b-B': (-.136, -.023, -.113, .001, .059, 12, -.114),
     'IT2a-A': (-.054, -.019, -.034, .002, -.014, 13, -.074), 'ZL3b-A': (-.075, -.022, -.053, .001, -.032, 14, -.077)}
SIZES = {'IT2a-A': 11081, 'IT2a-B': 22797, 'ZL3b-A': 11194, 'ZL3b-B': 23002}
rows = []
def add(cell, q, mine, theirs, line, alt=None, tol=TOL):
    ok = abs(mine - theirs) <= tol
    rows.append([cell, q, f'{mine:.4f}', theirs, f'{mine - theirs:+.4f}', tol, 'pass' if ok else 'FAIL',
                 '' if alt is None else f'{alt:.4f}', f'results/t928/README.md:{line}' if not ok else f'results/t928/README.md:{line}'])
for c in ('ZL3b-B', 'IT2a-B', 'ZL3b-A', 'IT2a-A'):
    xc, xr, L, pl, bmin, ln, rl = T[c]; r = R[c]
    rows.append([c, 'words', r['N'], SIZES[c], f"{r['N'] - SIZES[c]:+d}", 0, 'pass' if r['N'] == SIZES[c] else 'FAIL', '', 'results/t928/plan.md:10'])
    add(c, 'X_common', r['left']['X_common'], xc, ln, float(S[c]['X_common']))
    add(c, 'X_rare', r['left']['X_rare'], xr, ln, float(S[c]['X_rare']))
    add(c, 'L', r['left']['L'], L, ln, float(S[c]['L']))
    add(c, 'L_right (report only)', r['right']['L'], rl, 16)
    pl_mine = r['left']['p_low']
    rows.append([c, 'p_low (MC, 1000 shuffles)', f'{pl_mine:.3f}', pl, f'{pl_mine - pl:+.3f}', '', 'info' if pl_mine != pl else 'pass', '', f'results/t928/README.md:{ln}'])
    call_mine = 'below natural' if (r['left']['L'] < bmin and pl_mine <= .0025) else 'not below'
    rows.append([c, 'call vs README Bible min', call_mine, 'below natural', '', '', 'pass' if call_mine == 'below natural' else 'FAIL', '', f'results/t928/README.md:{ln}'])
with open(f'{out}/checks.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['cell', 'quantity', 'mine_exact_null', 'T928', 'diff', 'tol', 'result', 'mine_sorted_page_order', 'locus']); w.writerows(rows)
print(sum(r[6] == 'FAIL' for r in rows), 'fail of', len(rows))
