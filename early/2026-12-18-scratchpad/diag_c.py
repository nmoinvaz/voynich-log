import sys, random, collections
sys.path.insert(0, "/Users/nathan/Source/voynich-log-t385/scripts")
import t385_c_codenames as Cn
from pathlib import Path
T = Cn.T; T.mx.setup(sys.argv[1], sys.argv[4]); repo = Path(".").resolve(); hdr = T.headers(repo)
P = T.build(T.zl_lines(repo), "B", hdr)
orig = collections.Counter(w for p in P for l in p["lines"] for w in l)
Pn, mn, _ = Cn.plant_on(P, .01, 91)
S = Cn.scored(Pn)
hi = [(x, l) for x, l in S if l == "high"]
def word(x): sc, pi, li, k, pg = x; return Pn[pi]["lines"][li][k]
planted = lambda x: orig[word(x)] == 0
print("planted in high", sum(planted(x) for x, _ in hi), "of", len(hi), "; planted total hapax mid", sum(planted(x) for x, l in S), "in low", sum(planted(x) for x, l in S if l == "low"))
ts = Cn.tokshare_of(Pn)
ph = [x[4] for x, _ in hi if planted(x)]; rh = [x[4] for x, _ in hi if not planted(x)]
print("X/df planted-high", Cn.xdf(ts, ph), "real-high", Cn.xdf(ts, rh))
# first-line share
def fl(x): return x[2] == 0
print("first-line share: real high", sum(fl(x) for x, _ in hi if not planted(x)) / max(1, len(rh)), "low", sum(fl(x) for x, l in S if l == "low") / sum(1 for x, l in S if l == "low"))
