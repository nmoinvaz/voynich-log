"""Diagnostic only: run a T719 script with math.log2 replaced by a correctly rounded log2.
Usage: t1100_crlog2.py SCRIPT ARGS..."""
import functools
import math
import runpy
import sys

import gmpy2


@functools.lru_cache(maxsize=None)
def log2(x):
    return float(gmpy2.log2(gmpy2.mpfr(x, 53)))


math.log2 = log2
sys.argv = sys.argv[1:]
runpy.run_path(sys.argv[0], run_name="__main__")
