import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent)); import t1032_pre  # noqa
import sys, collections, random
from pathlib import Path
from t227_228 import bible_u
from t231_naibbe_hybrid import clean
from t328_gap_junction import lines
from t356_vertical_word import pour
from t376_display_forms import split, swaps, call
repo = Path(".").resolve()
L = lines(repo / "voynich_20261028/data/IT2a-n.txt")
B = pour(L, [w for w in (clean(x) for x in bible_u((Path.home() / "Source/voynich-log/dl/bible"), "Latin")) if w])
first, body = split(B)
cnt = collections.Counter(y for w in first for y in set(w))
for g, c in sorted(cnt.items()):
    n, wr, res = swaps(B, g)
    if n >= 30:
        x = call(n, wr, res)
        print("Latin", g, n, f"written {wr:.2f}", res[0], res[1], "->", x)
first, body = split(L)
for g in ("p", "f", "cph", "cfh"):
    Wb = [w for w in body.elements() if g in w]
    G = sorted({x for w in body for x in w} - {g})
    sw = lambda w, x: tuple(x if y == g else y for y in w)
    wr = sum(1 for w in Wb if body[w] > 1) / len(Wb)
    res = sorted(((sum(1 for w in Wb if body[sw(w, x)]) / len(Wb), x) for x in G), reverse=True)[:3]
    print("Voy body-words baseline", g, len(Wb), f"written(other occurrence) {wr:.2f}", [(round(s,2),x) for s,x in res])
