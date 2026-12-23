"""Seconds for one T530 write and one score (section A, seed 590); prints no results.
Usage: PYTHONHASHSEED=0 python3.14 -P -s -B t1078_time.py REPO BIBLES WORK DL SCRATCH"""
import sys, time
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t530_edge_revisions as E  # noqa: E402

M = E.M
start = time.time()
M.R.setup(); E.OUT = M.U.OUT
M.N.glyphs = M.glyphs; M.BASE.update(M.N.G)
for role in M.ROLES:
    M.GRAMMAR[role] = set().union(*(E.T8.pairs(M.glyphs(s)) for c, s in M.BASE.items() if M.column(c) == role))
for L in "AB": M.QUIRES[L] = M.quires(L)
M.STRICT, E.T8.edits = True, E.edits
print(f"setup {time.time() - start:.1f} s", flush=True)
for name, step in (("write", E.write), ("score", E.score)):
    start = time.time(); step(("t530", "A", 590)); print(f"{name} {time.time() - start:.1f} s", flush=True)
