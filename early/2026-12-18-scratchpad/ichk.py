import sys, collections, statistics
sys.path.insert(0, "/Users/nathan/Source/voynich-log-t419/scripts")
import mx
from t328_gap_junction import lines
from t412b_run_lengths import runs
L = [l for l in lines("voynich_20261028/data/ZL3b-n.txt") if l[0]=="B"]
by = collections.defaultdict(list); fr = collections.defaultdict(collections.Counter)
for pg, f, ln, *_ in runs(L, "i"):
    i = f.index("#"); ctx = (f[i-1] if i else "^", f[i+1] if i+1 < len(f) else "$")
    by[(ctx, len(f)-1)].append(ln); fr[(ctx, len(f)-1)]["".join(f)] += 1
for k in sorted(by, key=lambda k: -len(by[k]))[:14]:
    v = by[k]; print(k, len(v), round(statistics.mean(v),2), collections.Counter(v).most_common(3), fr[k].most_common(3))
