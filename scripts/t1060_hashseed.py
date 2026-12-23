"""T1060: does scorecard's drift measure depend on Python's hash seed? Prints (rho, p) for Voynich A and B.
Usage: PYTHONHASHSEED=N python3 -P -s -B t1060_hashseed.py REPO BIBLES WORK DL"""
import os, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mx, scorecard as SC  # noqa: E402

mx.setup(sys.argv[1], sys.argv[4])
for L in "AB":
    print(os.environ["PYTHONHASHSEED"], L, *SC.drift(SC.equal_pages(SC.structure(L))))
