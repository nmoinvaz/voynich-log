"""Run a script with multiprocessing.Pool replaced by an in-process serial one. Usage: t1164_serial.py SCRIPT ARGS..."""
import multiprocessing
import runpy
import sys


class Pool:
    def __init__(self, processes=None, initializer=None, initargs=()):
        if initializer:
            initializer(*initargs)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def map(self, func, jobs, chunksize=None):
        return [func(j) for j in jobs]


multiprocessing.Pool = Pool
sys.argv = sys.argv[1:]
runpy.run_path(sys.argv[0], run_name="__main__")
