"""T1087: time one T590 generation and measure, printing only the seconds.
Usage: PYTHONHASHSEED=0 python3.14 -P -s -B t1087_time.py REPO BIBLES WORK DL SCRATCH DL"""
import sys, time
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
t0 = time.monotonic()
import t590_section_leaves as S  # noqa: E402

out = Path(sys.argv[5]).resolve(); (out / "grid").mkdir(parents=True, exist_ok=True)
S.R.setup(out)
rows = S.pages()
S.H.IDX.update({L: S.H.halves(L, rows) for L in "AB"})
t1 = time.monotonic()
S.H.run(((.5, "B", .05, 480), "grid"))
print(f"setup {t1 - t0:.1f} s, one B text {time.monotonic() - t1:.1f} s")
