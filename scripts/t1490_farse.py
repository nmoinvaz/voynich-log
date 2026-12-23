"""T1490: spread of the far mean and the difference over other far-sample seeds (A+B, reviewed conventions).
Usage: t1490_farse.py DATA_DIR OUT_FILE"""
import os
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1490_recount as r  # noqa: E402

BASE = dict(loader='B', merge='yes', wf='az', lines='words', start='pct', tilde='drop',
            topties='insertion', sheetF='yes', far='sample', dir='first')
path = sys.argv[1].rstrip('/') + '/ivtff/ZL3b-n.txt'
pages, order = r.load(path, 'B', BASE)
use, data, top = r.build(pages, order, BASE)
rows = []
for seed in range(1, 31):
    o = dict(BASE, farseed=str(seed))
    V = {L: r.group_rev(use, data, pages, L, o) for L in 'AB'}
    near, far = V['A'][0] + V['B'][0], V['A'][1] + V['B'][1]
    m = lambda us: sum(a for a, _ in us) / sum(b for _, b in us)
    rows.append((seed, m(near), m(far), m(near) - m(far)))
fm = [x[2] for x in rows]
df = [x[3] for x in rows]
lines = ['far-sample seed, near, far, near - far (A+B; seed 17 is the reviewed code, not in this list)']
lines += ['%d %.4f %.4f %+.4f' % x for x in rows]
lines.append('far mean: mean %.4f SD %.5f; diff: mean %+.4f SD %.5f' % (
    statistics.mean(fm), statistics.stdev(fm), statistics.mean(df), statistics.stdev(df)))
open(sys.argv[2], 'w').write('\n'.join(lines) + '\n')
print('\n'.join(lines[-1:]))
