"""Check the block distribution against brute force on small blocks."""
import itertools, random, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t1350_core import blockdist

rng = random.Random(1)
for trial in range(3000):
    mid = [rng.randrange(3) for _ in range(rng.randrange(2, 8))]
    f0, f1, last = (rng.randrange(3) for _ in range(3))
    c = Counter()
    for p in itertools.permutations(mid):
        s = (f0, f1, *p, last)
        c[sum(x == (0) and y == 1 for x, y in zip(s, s[1:]))] += 1
    n = sum(c.values())
    d = blockdist(f0, f1, last, mid.count(0), mid.count(1), mid.count(2))
    for k in range(max(len(d), max(c) + 1)):
        assert abs((d[k] if k < len(d) else 0) - c[k] / n) < 1e-12, (f0, f1, mid, last, d, c)
print('3000 blocks agree')
