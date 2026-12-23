"""Times T503's setup and one composed run without showing its output. Usage: PYTHONHASHSEED=0 t1055_time.py REPO BIBLES WORK DL"""
import sys, time
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
t0 = time.perf_counter()
import t503_sheet_common as S  # noqa: E402

S.mx.setup(sys.argv[1], sys.argv[4])
for L in "AB":
    S.V[L] = S.SC.structure(L); S.TV[L] = S.T4.measures(S.V[L], S.T4.SEED); S.TAB[L] = S.TW.table(S.SC.words(S.V[L]))
    S.SUITS[L] = S.T9.suits(L); S.BOUNDS[L] = S.T9.bounds(L)
    S.GRAMMAR[L] = [set().union(*map(S.T8.pairs, col)) for col in S.TAB[L]]
t1 = time.perf_counter()
S.run(("common", "A", 0, 455))
t2 = time.perf_counter()
print(f"setup {t1 - t0:.1f} s, one composed run {t2 - t1:.1f} s")
