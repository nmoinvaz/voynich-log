import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent)); import t1032_pre  # noqa
import collections, random
from pathlib import Path
from t328_gap_junction import lines
from t376_display_forms import split, swaps, call
L = lines(Path("voynich_20261028/data/ZL3b-n.txt").resolve())
bodyL = [l for l in L if not l[4]]
nfirst = sum(1 for l in L if l[4]); print("first lines", nfirst, "body lines", len(bodyL))
r = random.Random(1)
hits = collections.Counter(); tried = collections.Counter(); ex = []
for it in range(100):
    idx = set(r.sample(range(len(bodyL)), nfirst))
    P = [(a, b, c, d, True if i in idx else False, f) for i, (a, b, c, d, e, f) in enumerate(bodyL)]
    first, body = split(P)
    cnt = collections.Counter(y for w in first for y in w)
    for g in ["p", "f", "cph", "cfh", "t", "k", "cth", "ckh", "l", "r", "s", "d", "n", "m", "o", "a", "y", "q", "e"]:
        if cnt[g] < 30 or not any(g in w for w in body): continue
        n, wr, res = swaps(P, g)
        if n < 30: continue
        tried[g] += 1; x = call(n, wr, res)
        if x: hits[g] += 1; ex.append((g, x, n, round(wr,2), res[0], res[1]))
print("rule positives under random pseudo-first-lines (placebo), per glyph:", {g: f"{hits[g]}/{tried[g]}" for g in tried})
print(ex[:8])
