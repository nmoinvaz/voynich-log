"""T1074: run an old script unchanged with every multiprocessing pool held to one worker.
Usage: t1074_run.py SCRIPT [ARGS...]"""
import multiprocessing.context, os, runpy, sys

sys.dont_write_bytecode = True
_pool = multiprocessing.context.BaseContext.Pool


def one(self, processes=None, *a, **k):
    print("t1074: pool held to 1 worker (asked %s)" % processes, file=sys.stderr, flush=True)
    return _pool(self, 1, *a, **k)


multiprocessing.context.BaseContext.Pool = one
script = os.path.abspath(sys.argv[1])
sys.path.insert(0, os.path.dirname(script))
sys.argv = [script] + sys.argv[2:]
runpy.run_path(script, run_name="__main__")
