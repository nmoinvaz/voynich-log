"""Unit and form counts per stratum: margins only, no neighbor letters."""
import os
from collections import Counter

from t1763_load import PAIRS, digest, units

OUT = os.environ.get('T1763_OUT') or os.path.join(os.path.dirname(__file__), '..', 'results',
                                                  't1763')

rows, stats = units()
os.makedirs(OUT, exist_ok=True)

with open(os.path.join(OUT, 'loader.tsv'), 'w') as f:
    for key in sorted(stats):
        f.write(f'{key}\t{stats[key]}\n')
    f.write(f'units\t{len(rows)}\nunit digest\t{digest(rows)}\n')

strata = Counter((u.edge, u.pair, u.writer, u.book, u.form) for u in rows)
keys = sorted({k[:4] for k in strata}, key=lambda k: (k[0], k[1], int(k[2]), k[3]))
with open(os.path.join(OUT, 'counts.tsv'), 'w') as f:
    f.write('edge\tpair\twriter\tbook\tplain\tmarked\n')
    for k in keys:
        edge, pair, writer, book = k
        f.write(f'{edge}\t{"/".join(PAIRS[pair])}\t{writer}\t{book}\t'
                f'{strata[k + (0,)]}\t{strata[k + (1,)]}\n')

print('edge\tpair\tplain\tmarked\tof which capitals\tof which across punctuation')
for edge in ('initial', 'final', 'internal'):
    for pair in range(len(PAIRS)):
        sel = [u for u in rows if u.edge == edge and u.pair == pair]
        print(f'{edge}\t{"/".join(PAIRS[pair])}\t{sum(u.form == 0 for u in sel)}\t'
              f'{sum(u.form for u in sel)}\t{sum(u.cap for u in sel)}\t'
              f'{sum(u.punct for u in sel)}')
