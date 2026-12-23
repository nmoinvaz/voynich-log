"""Time setup and one T541 text, printing no result. Usage: PYTHONHASHSEED=0 ... t1001_time.py REPO BIBLES WORK DL OUTDIR SLOTDL"""
import sys, time
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
t0 = time.time()
import t541_regular_joins as X  # noqa: E402

X.C.setup(); X.K.T8.edits = X.K.edits; X.F.place = X.place
print(f"setup {time.time() - t0:.1f} s")
t = time.time(); T, truth = X.generate("B", .25, 480, True); print(f"one B text {time.time() - t:.1f} s")
t = time.time(); ds, _ = X.M.desks("revise", "B", X.T.CELL["r"], 480); X.M.recover(T, truth, "B", ds); print(f"one B reading {time.time() - t:.1f} s")
for L in "AB": X.T.VOY[L] = {"words": X.SC.words(X.SC.structure(L))}
t = time.time(); X.T.measure(T, "B"); print(f"one B measure {time.time() - t:.1f} s")
