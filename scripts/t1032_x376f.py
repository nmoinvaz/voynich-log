import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent)); import t1032_pre  # noqa
import collections, random
from pathlib import Path
from t227_228 import bible_u
from t231_naibbe_hybrid import clean
from t328_gap_junction import lines
from t356_vertical_word import pour
from t376_display_forms import swaps, call
L = lines(Path("voynich_20261028/data/ZL3b-n.txt").resolve())
B = pour(L, [w for w in (clean(x) for x in bible_u((Path.home() / "Source/voynich-log/dl/bible"), "Latin")) if w])
for cls in ("c", "ae", "ei", "ts", "ct", "co"):
    r = random.Random(5); P = []
    for lg, pg, ws, gaps, st, en in B:
        ws = [tuple(w) for w in ws]
        if st: ws = [tuple("K" if y in cls and r.random() < .8 else y for y in w) for w in ws]
        P.append((lg, pg, ws, gaps, st, en))
    n, wr, res = swaps(P, "K"); print("K replaces", cls, "n", n, "written", round(wr, 2), [(round(s, 2), x) for s, x in res[:3]], "->", call(n, wr, res))
