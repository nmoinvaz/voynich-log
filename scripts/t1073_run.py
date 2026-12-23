"""T1073: run a committed T513 script unchanged, with every multiprocessing pool held to one worker.
Usage: t1073_run.py SCRIPT ARGS..."""
import multiprocessing, runpy, sys
sys.dont_write_bytecode = True
real = multiprocessing.get_context


class OneWorker:
    def __init__(self, ctx): self.ctx = ctx
    def Pool(self, processes=None, *a, **k): return self.ctx.Pool(1, *a, **k)


multiprocessing.get_context = lambda method=None: OneWorker(real(method))
sys.argv = sys.argv[1:]
runpy.run_path(sys.argv[0], run_name="__main__")
