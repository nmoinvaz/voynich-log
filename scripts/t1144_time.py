"""T1144: time one T454 match() call (control (a), A size). Usage: t1144_time.py REPO BIBLES WORK DL"""
import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t454_tironian as t

t0 = time.time()
repo, dl = Path(sys.argv[1]), Path(sys.argv[4]); t.mx.setup(repo, dl)
bib = [t.abbreviate(w, True) for w in map(t.norm, t.bible(dl, "Latin")) if w]
lens = [len(ws) for lang, _, ws, _, _ in t.zl_lines(repo) if lang == "A"]
print("load", round(time.time() - t0, 1), "s", len(bib), "words", file=sys.stderr)
src = t.cut(bib[t.HELD:], lens); used = sum(map(len, src))
ref = t.profile(t.cut(bib[:t.HELD] + bib[t.HELD + used:], lens, True))
t0 = time.time(); _, r = t.recover(src, ref, t.SEED); print("one recover (10 starts)", round(time.time() - t0, 1), "s", r, file=sys.stderr)
