"""Run t606_pair_scorecard.py unchanged with its process pool held to one worker.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t1013_run.py <t606 arguments>"""
import multiprocessing, runpy, sys
from multiprocessing import context
from pathlib import Path

_pool = context.BaseContext.Pool


def one_worker(self, processes=None, *a, **k):
    return _pool(self, 1, *a, **k)


context.BaseContext.Pool = one_worker
script = str(Path(__file__).resolve().parent / "t606_pair_scorecard.py")
sys.argv[0] = script
runpy.run_path(script, run_name="__main__")
