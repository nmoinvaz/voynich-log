"""T867, added after the score: the same D with every frame mean taken from B lines only.

Usage: t867_bframes.py IVTFF_DIR OUTDIR
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t867_squeeze as q

ivtff, out = Path(sys.argv[1]), Path(sys.argv[2])
result = {}
for name in q.NAMES:
    rows = [r for r in q.reading(ivtff, name)[0] if r[1] == "B"]
    number = {p: i for i, p in enumerate(sorted({r[0] for r in rows}))}
    text = q.Text([(number[r[0]], *r[1:]) for r in rows])
    got, placebo = text.pair(text.mark, text.b)
    result[name] = {"line end": q.show(got), "placebo": q.show(placebo), **q.call(got, placebo)}
    print(name, result[name])
q.t.save(out, "bframes", result)
