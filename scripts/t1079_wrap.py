"""T1079: run scripts/t582_vocab.py unchanged, with its pool forked and capped at 2 processes.
Usage: t1079_wrap.py REPO BIBLES WORK DL OUTDIR MODE"""
import multiprocessing, runpy, sys
from pathlib import Path

multiprocessing.set_start_method("fork")  # workers read a global set under __main__
_Pool = multiprocessing.Pool
multiprocessing.Pool = lambda processes=None, *a, **k: _Pool(min(processes or 2, 2), *a, **k)
script = Path(__file__).with_name("t582_vocab.py")
sys.argv[0] = str(script)
runpy.run_path(str(script), run_name="__main__")
