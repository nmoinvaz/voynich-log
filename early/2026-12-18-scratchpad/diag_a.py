import sys, random, statistics, collections
LGS = sys.argv[1:]; sys.argv = ["x", ".", "/Users/nathan/Source/voynich-log/dl/bible", "/Users/nathan/Source/voynich-log-t422/scripts", "/Users/nathan/Source/voynich-log/dl", "/tmp/x"]
sys.path.insert(0, '/Users/nathan/Source/voynich-log-t422/scripts')
import t422a_close_echo_peak as T
from pathlib import Path
ZL = T.lines(Path('voynich_20261028/data/ZL3b-n.txt'))
for lg in LGS:
    LL = [l for l in ZL if l[0] == lg]
    for mode in ('T357 strata', 'page only', 'page x parity'):
        v = []
        for k in range(10):
            rr = random.Random(500 + k); X = T.shuffle_mid(LL, rr); toks, ups = T.build(X)
            if mode == 'page only': toks = [((s[0],), w, h) for s, w, h in toks]
            if mode == 'page x parity': toks = [((s[0], s[2]), w, h) for s, w, h in toks]
            sizes = collections.Counter(s for s, _, _ in toks)
            v.append(T.run(toks, ups, rr, 60, [(0,)])[(0,)]['F1']['oe'][0])
        print(lg, mode, 'mean O/E_0 %.3f' % statistics.mean(v), 'sd %.3f' % statistics.pstdev(v), 'median stratum size', statistics.median(sizes.values()), flush=True)
