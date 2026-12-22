"""T945: base reading with pages sorted by page-name string (the reviewed code's order) instead of file order."""
import sys, os, collections, csv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t945_recount as R
from t945_parse import cells
d, out = sys.argv[1], sys.argv[2]
rows = []
for tag in ('ZL3b', 'IT2a'):
    c = cells(f'{d}/{tag}-n.txt')
    for k in 'AB':
        items = sorted(enumerate(c[k]), key=lambda t: (t[1][0], t[0]))
        w = [t[1][2] for t in items]
        seq, cnt, top, T = R.prepare(w); hist = collections.Counter(cnt); obs = R.distinct_side(seq, T, 'left'); x = {}
        for nm, band in (('c', R.COMMON), ('r', R.RARE)):
            e = sum(float(R.exact_mean(cnt[top[r - 1]], hist, len(w))) for r in band)
            x[nm] = R.band_sum(obs, top, band) / e - 1
        rows.append([f'{tag}-{k}', len(w), round(x['c'], 4), round(x['r'], 4), round(x['c'] - x['r'], 4)]); print(rows[-1])
with open(f'{out}/order_sorted.csv', 'w', newline='') as f:
    wr = csv.writer(f); wr.writerow(['cell', 'words', 'X_common', 'X_rare', 'L']); wr.writerows(rows)
