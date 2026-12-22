"""Time setup and one T533 text, printing no result. Usage: PYTHONHASHSEED=0 ... t969_time.py REPO BIBLES WORK DL OUTDIR SLOTDL"""
import sys, time
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
t0 = time.time()
import t533_edge_card as X  # noqa: E402

M = X.M
M.R.setup(); X.C.hook(); M.F.place = X.P.place; M.Desk.use = X.use
M.N.glyphs = M.glyphs; M.BASE.update(M.N.G)
for role in M.ROLES:
    M.GRAMMAR[role] = set().union(*(X.T8.pairs(M.glyphs(s)) for c, s in M.BASE.items() if M.column(c) == role))
for L in "AB": M.QUIRES[L] = M.quires(L)
M.STRICT, X.T8.edits, X.E.EDGE = True, X.E.edits, True
print(f"setup {time.time() - t0:.1f} s")
t = time.time(); T, _ = X.made("B", .4, X.R_REV, 480); print(f"one B text and reader {time.time() - t:.1f} s")
t = time.time(); X.measure(T); print(f"one B measure {time.time() - t:.1f} s")
