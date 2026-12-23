"""T1015: run an old script unchanged, with its multiprocessing pools cut to one worker.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t1015_one_worker.py SCRIPT ARGS..."""
import multiprocessing.context as mc
import runpy, sys

pool = mc.BaseContext.Pool
mc.BaseContext.Pool = lambda self, processes=None, *a, **k: pool(self, 1, *a, **k)
sys.argv = sys.argv[1:]
runpy.run_path(sys.argv[0], run_name="__main__")
