"""T1598 diagnostic, outside the plan: the two sweep cells that missed tolerance, under one hash seed.
Usage: t1598_cells.py"""
import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
repo, dl = Path.home() / "Source/voynich-research", Path.home() / "Source/voynich-log/dl"
sys.argv = [sys.argv[0], str(repo), str(dl / "bible"), "x", str(dl)]
import mx, t487_sweep as S  # noqa: E402

mx.setup(repo, dl)
T, SC, TW = S.T, S.SC, S.TW
for L in "AB":
    T.V[L] = SC.structure(L)
T.TAB["A"] = TW.table(SC.words(T.V["A"])); T.SUITS["A"] = T.suits("A"); T.BOUNDS["A"] = T.bounds("A")
for job in ((.05, 456), (.2, 456)):
    print(f"{os.environ['PYTHONHASHSEED']}\t{job[0]}\t{job[1]}\t{S.rho(job)[0]!r}")
