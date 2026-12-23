"""T1110 exploratory, run after the recount: spread of the reviewed code's shuffle SD over seeds."""
import sys, json, pathlib, statistics
from random import Random
sys.path.insert(0, sys.argv[1])
import numpy as np
import t788_forms as T
root = pathlib.Path(sys.argv[2])
d, meta = T.real(root / 'dl/ivtff/GC2a-n.txt', root / 'results/t442/t442b_tables.json')
rows = []
for seed in [T.SEED + 2] + list(range(5000, 5012)):
    obs, p, null = d.test(d.y, d.shuffles(T.generator(Random(seed))))
    rows.append((seed, round(float(null.std()), 3), round(float(np.quantile(null, .95)), 3), round(p, 4)))
    print(rows[-1], flush=True)
sds = [r[1] for r in rows[1:]]
print('other-seed SD mean', round(statistics.mean(sds), 3), 'sd', round(statistics.stdev(sds), 3))
json.dump(rows, open(sys.argv[3], 'w'))
