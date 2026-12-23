"""T1136: time T392's per-language work on one Bible, without showing any result. T392 modules read argv at import. Usage: t1136_time.py REPO BIBLES WORK DL"""
import random, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t392_cv_language as t  # noqa: E402

bib, name = Path(sys.argv[2]), "English"
t0 = time.time()
ws = [w for w in (t.norm(x) for x in t.bible_u(bib, name)) if w]
for m in ("full", "core"): t.profile(ws[:t.HALF], m)
coded = t.homophonic(ws[t.HALF:2 * t.HALF], [str(i) for i in range(28)], random.Random(0)); t.sukhotin(coded)
print(f"one language: {time.time() - t0:.1f} s")
