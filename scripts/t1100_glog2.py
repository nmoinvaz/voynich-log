"""Diagnostic only: run a T719 script with math.log2 replaced by glibc's log2, built by t1100_glog2_build.sh.
Usage: GLOG2=LIBRARY t1100_glog2.py SCRIPT ARGS..."""
import ctypes
import functools
import math
import os
import runpy
import sys

lib = ctypes.CDLL(os.environ["GLOG2"])
lib.glibc_log2.restype = ctypes.c_double
lib.glibc_log2.argtypes = [ctypes.c_double]
math.log2 = functools.lru_cache(maxsize=None)(lib.glibc_log2)
sys.argv = sys.argv[1:]
runpy.run_path(sys.argv[0], run_name="__main__")
