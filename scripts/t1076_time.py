"""Time setup, one parse and 500 null draws of T558, printing no result.
Usage: t1076_time.py REPO BIBLES WORK DL OUTDIR SLOTDL"""
import sys, time
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t558_it2a_split as A  # noqa: E402

t = time.time()
def lap(name):
    global t
    print(f"{name} {time.time() - t:.1f} s", flush=True); t = time.time()

A.R.setup(); lap("setup")
V = A.voy(A.IT); lap("parse")
a = A.M.analyze(V["B"]); lap("analyze")
A.M.null_test(a, [A.TARGET], draws=500); lap("500 draws")
