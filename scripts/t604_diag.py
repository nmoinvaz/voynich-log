"""T604 diagnosis of the failed controls (no label set scored). Usage as t604_label_oneoffs.py."""
import random, statistics, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx
from t599_name_syllables import load, pools, Pool
import t604_label_oneoffs as T

repo, dl = Path(sys.argv[1]).resolve(), Path(sys.argv[4]).resolve()
vx.setup(repo, dl)
labels, running, _ = load(repo / "voynich_20261028/data/ZL3b-n.txt")
pool = Pool(pools(running)[0]); n = 964
def found(s):
    c = Counter(s); h = [w for w in c if c[w] == 1]
    return sum(pool.count[w] - 1 > 0 for w in h) / len(h), len(h), statistics.mean(map(len, h))
for seed in (605, 7001):
    rnd = random.Random(seed)
    v = [found(rnd.sample(pool.words, n)) for _ in range(1000)]
    f = [x[0] for x in v]
    print(seed, "found mean %.4f sd %.4f  oneoffs mean %.1f sd %.1f  len mean %.3f" % (
        statistics.mean(f), statistics.stdev(f), statistics.mean(x[1] for x in v), statistics.stdev(x[1] for x in v),
        statistics.mean(x[2] for x in v)))
# rate of p<.05 for found with 1000 fresh samples vs the Random(605) null
rnd = random.Random(605); null = [found(rnd.sample(pool.words, n))[0] for _ in range(1000)]
rnd = random.Random(8000); hits = sum(T.p_value("found", found(rnd.sample(pool.words, n))[0], null) < .05 for _ in range(2000))
print("found p<.05 rate over 2000 fresh:", hits / 2000)
# planted-style draw: distinct singleton types, k = 623 vs k = 462
for k in (462, 623):
    prnd = random.Random(1)
    got = [T.singleton_draws(pool, n, k, set(), prnd) for _ in range(30)]
    print("planted k", k, "found %.4f len %.3f" % (statistics.mean(sum(pool.count[w] - 1 > 0 for w in g) / k for g in got),
                                               statistics.mean(statistics.mean(map(len, g)) for g in got)))
