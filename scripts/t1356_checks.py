import sys, csv, math
# usage: t1356_checks.py RESULTS_DIR   (reads code_groups.csv, writes checks.csv)
R = sys.argv[1]
rows = list(csv.reader(open(R + '/code_groups.csv')))
own = {}
for i, r in enumerate(rows[1:], 2):
    own[(r[0], r[1])] = (i, r)
MD = 'results/t162_169.md'
tgt = {('hand', '1'): (35, 6598, 7.2), ('hand', '2'): (36, 7353, 6.6), ('hand', '3'): (37, 7388, 7.0),
       ('hand', '4'): (38, 343, 17.8), ('hand', '5'): (39, 697, 12.5),
       ('section', 'B'): (41, 4410, 4.8), ('section', 'C'): (42, 445, 17.5), ('section', 'H'): (43, 7716, 7.5),
       ('section', 'P'): (44, 1180, 11.4), ('section', 'S'): (45, 7216, 6.8), ('section', 'T'): (46, 1479, 8.7)}
out = [['id', 'kind', 'target', 'own', 'tolerance', 'status', 'target_loc', 'own_loc']]
for k, (ln, n, sh) in tgt.items():
    i, r = own[k]
    out.append([f'{k[0]}_{k[1]}_words', 'exact', n, r[3], 'exact', 'pass' if int(r[3]) == n else 'FAIL', f'{MD}:{ln}', f'{R}/code_groups.csv:{i}'])
    out.append([f'{k[0]}_{k[1]}_share', 'exact', sh, r[5], 'rounds to printed 1 dp', 'pass' if float(r[5]) == sh else 'FAIL', f'{MD}:{ln}', f'{R}/code_groups.csv:{i}'])
DR = 500
for t, ln, cv, pv in (('hand', 40, 90, 0.006), ('section', 47, 166, 0.002)):
    i, r = own[(t, 'chi2')]
    c = float(r[5])
    out.append([f'{t}_chi2', 'exact', cv, r[5], 'rounds to printed integer', 'pass' if round(c) == cv else 'FAIL', f'{MD}:{ln}', f'{R}/code_groups.csv:{i}'])
    i, r = own[(t, 'p')]
    p = float(r[5]); floor = 1 / (DR + 1)
    se = math.sqrt(p * (1 - p) / DR)
    tol = 4 * math.sqrt(2) * se + 0.0005
    if pv <= round(floor, 3) + 1e-9:
        ok = abs(p - floor) < 1e-9 or abs(p - pv) <= tol
        tx = f'floor matches floor, else {tol:.4f}'
    else:
        ok = abs(p - pv) <= tol
        tx = f'{tol:.4f}'
    out.append([f'{t}_p', 'draw', pv, r[5], tx, 'pass' if ok else 'FAIL', f'{MD}:{ln}', f'{R}/code_groups.csv:{i}'])
    out.append([f'{t}_call', 'call', 'dependent (p<0.01)', 'dependent' if p < 0.01 else 'independent', 'same call', 'pass' if p < 0.01 else 'FAIL', f'{MD}:{ln}', f'{R}/code_groups.csv:{i}'])
with open(R + '/checks.csv', 'w', newline='') as f:
    csv.writer(f, lineterminator='\n').writerows(out)
print(sum(1 for r in out[1:] if r[5] == 'FAIL'), 'fails of', len(out) - 1)
