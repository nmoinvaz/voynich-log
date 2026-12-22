"""Run an old script unchanged, with its process pools held to one worker.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t983_run.py SCRIPT [ARGS...]"""
import multiprocessing, runpy, sys

_get = multiprocessing.get_context


class OneWorker:
    def __init__(self, method): self.ctx = _get(method)
    def Pool(self, processes=None, *a, **k): return self.ctx.Pool(1, *a, **k)


multiprocessing.get_context = OneWorker
sys.argv = sys.argv[1:]
runpy.run_path(sys.argv[0], run_name="__main__")
