import sys, collections
sys.path.insert(0, "/Users/nathan/Source/voynich-log-t412/scripts")
from t328_gap_junction import lines
for f in ("ZL3b-n", "IT2a-n"):
    L = lines(f"voynich_20261028/data/{f}.txt")
    c = collections.Counter(u for l in L for w in l[2] for u in w)
    n = sum(c.values())
    print(f, n, [(u, k) for u, k in sorted(c.items(), key=lambda x: x[1]) if k / n < .003])
