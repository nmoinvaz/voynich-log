"""Time one A base text and one T514 scoring run; prints times only. Usage: t1070_time.py REPO BIBLES WORK DL"""
import sys, time
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t514_pen_slips as P  # noqa: E402

t0 = time.time()
P.mx.setup(sys.argv[1], sys.argv[4])
L = "A"
P.V[L] = P.SC.structure(L); P.TV[L] = P.T4.measures(P.V[L], P.T4.SEED); P.TAB[L] = P.TW.table(P.SC.words(P.V[L]))
P.SUITS[L] = P.T9.suits(L); P.BOUNDS[L] = P.T9.bounds(L)
P.GRAMMAR[L] = [set().union(*map(P.T8.pairs, col)) for col in P.TAB[L]]
t1 = time.time(); P.BASE[L, 455] = P.base((L, 455))
t2 = time.time(); P.run((L, .2, 455))
t3 = time.time()
print(f"setup {t1 - t0:.1f} s, base {t2 - t1:.1f} s, run {t3 - t2:.1f} s")
