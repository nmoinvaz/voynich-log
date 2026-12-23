"""Run scripts/t805_strings.py unchanged with its process pool replaced by a serial one. Usage: t1238_serial.py ARGS_OF_T805_STRINGS"""
import concurrent.futures, runpy, sys
from pathlib import Path


class Serial:
    def __init__(self, *a, **k): pass
    def __enter__(self): return self
    def __exit__(self, *a): return False
    def map(self, fn, it): return map(fn, list(it))

    def submit(self, fn, *a):
        f = concurrent.futures.Future(); f.set_result(fn(*a)); return f


concurrent.futures.ProcessPoolExecutor = Serial
script = Path(__file__).resolve().parent / "t805_strings.py"
sys.argv = [str(script)] + sys.argv[1:]
runpy.run_path(str(script), run_name="__main__")
