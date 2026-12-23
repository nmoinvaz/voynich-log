"""Run a committed script unchanged, with its worker pool held to one. Usage: t1156_one_worker.py SCRIPT ARGS..."""
import multiprocessing.context, runpy, sys
from pathlib import Path

sys.dont_write_bytecode = True
_pool = multiprocessing.context.BaseContext.Pool
multiprocessing.context.BaseContext.Pool = lambda self, processes=None, *a, **k: _pool(self, 1, *a, **k)
sys.argv = sys.argv[1:]
sys.path.insert(0, str(Path(sys.argv[0]).resolve().parent))
runpy.run_path(sys.argv[0], run_name="__main__")
