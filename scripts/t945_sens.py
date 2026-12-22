"""T945: L, X under alternate readings of unstated parse steps (exact null, no shuffles)."""
import sys, os, csv, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t945_recount as R
from t945_parse import cells
d, out = sys.argv[1], sys.argv[2]
ALTS = [('base', {}), ('keep ? words only dropped (@, \' words kept)', dict(q='dropword')), ('all words kept', dict(q='keep')),
        ('fRos included', dict(fros='include')), ('all words + fRos', dict(q='keep', fros='include')),
        ('comma joins', dict(comma='join')), ('gaps join', dict(gaps='join')), ('second branch', dict(branch=1)),
        ('apostrophe dropped, all words kept', dict(q='keep', apos='drop'))]
rows = []
for name, o in ALTS:
    for tag in ('ZL3b', 'IT2a'):
        c = cells(f'{d}/{tag}-n.txt', o)
        for k in 'AB':
            w = [x[2] for x in c[k]]; seq, cnt, top, T = R.prepare(w); hist = collections.Counter(cnt)
            obs = R.distinct_side(seq, T, 'left'); x = {}
            for nm, band in (('c', R.COMMON), ('r', R.RARE)):
                e = sum(float(R.exact_mean(cnt[top[r - 1]], hist, len(w))) for r in band)
                x[nm] = R.band_sum(obs, top, band) / e - 1
            rows.append([name, f'{tag}-{k}', len(w), round(x['c'], 4), round(x['r'], 4), round(x['c'] - x['r'], 4)])
            print(rows[-1], flush=True)
with open(f'{out}/sensitivity.csv', 'w', newline='') as f:
    wr = csv.writer(f); wr.writerow(['reading', 'cell', 'words', 'X_common', 'X_rare', 'L']); wr.writerows(rows)
