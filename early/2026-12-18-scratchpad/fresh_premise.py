import sys
from pathlib import Path
sys.path.insert(0, sys.argv[3])
import mx
mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]).resolve()
fab = repo / "research/2026-12-19-fabrication"; sys.path.insert(0, str(fab)); argv = sys.argv; sys.argv = [argv[0]]
import fabriquer3 as F3
sys.argv = argv
def one_edit(a, b):
    la, lb = len(a), len(b)
    if abs(la - lb) > 1: return False
    if la == lb: return sum(x != y for x, y in zip(a, b)) <= 1
    if la > lb: a, b = b, a
    i = 0
    while i < len(a) and a[i] == b[i]: i += 1
    return a[i:] == b[i + 1:]
for L in ("A", "B"):
    V = F3.B.voynich("ZL", L); prev = []; n = f_id = f_near = 0
    for pg in V:
        cur = []
        for l in pg:
            for w in l:
                if not w: continue
                pool = cur[-60:] + prev
                n += 1
                if w not in pool:
                    f_id += 1
                    if not any(one_edit(w, x) for x in pool): f_near += 1
                cur.append(w)
        prev = cur
    print(f"{L}: tokens {n}, no identical in view {f_id/n:.1%}, no identical or one-edit in view {f_near/n:.1%}")
