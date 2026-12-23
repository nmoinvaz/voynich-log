"""T1232: page and slot counts that T799's text states but its output files do not hold. Usage: t1232_counts.py IVTFF_DIR"""
import collections, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t799_quire as T  # noqa: E402

for rd in T.P.READINGS:
    path = Path(sys.argv[1]) / T.P.FILE[rd]
    pages = T.P.cell(T.P.load(path), "B"); m = T.meta(path)
    st, info = T.load(path)
    print(rd, "B pages", len(pages), "slots", sum(len(T.P.grams(s)) for s in st), "cross-page slots", T.P.stat(st)[0])
    for q in sorted({x["Q"] for x in info}):
        sec = collections.Counter(x["I"] for x in info if x["Q"] == q)
        print(" quire", q, "pages", sum(sec.values()), "by section", dict(sorted(sec.items())))
    print(" section B pages", sum(x["I"] == "B" for x in info))
