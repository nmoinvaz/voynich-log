import collections, math, sys
from pathlib import Path
W = Path(sys.argv[3]); sys.path.insert(0, str(W))
import mx
from t130_133 import zl_lines
from t316_acrostic import paragraphs
from t223_solver3 import pliny
mx.setup(sys.argv[1], sys.argv[4]); rows = zl_lines(Path(sys.argv[1]).resolve())
H = lambda c: -sum(v / sum(c.values()) * math.log2(v / sum(c.values())) for v in c.values())
def cond(pairs):
    by = collections.defaultdict(collections.Counter)
    for a, b in pairs: by[a][b] += 1
    n = len(pairs); return sum(sum(c.values()) / n * H(c) for c in by.values())
for lang in "AB":
    P = paragraphs(rows, lang); s = [l[0][0] for p in P for l in p]; c = collections.Counter(s)
    pairs = [(a[0][0], b[0][0]) for p in P for a, b in zip(p, p[1:])]
    print(lang, "lines", len(s), "H", round(H(c), 3), "H(next|prev)", round(cond(pairs), 3), "symbols>=1%", sum(v >= .01 * len(s) for v in c.values()))
    print("  ", [(g, round(v / len(s), 3)) for g, v in c.most_common(12)])
L = [ch for ch in "".join(pliny(Path(sys.argv[4]), range(20, 28)))]
cl = collections.Counter(L); print("Pliny letters H", round(H(cl), 3), "H(next|prev)", round(cond(list(zip(L, L[1:]))), 3), "n letters", len(cl))
