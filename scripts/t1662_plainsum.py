"""Run a script with sum() adding floats left to right, as Python did before 3.12.

usage: t1662_plainsum.py <script> [arguments]
"""
import builtins
import pathlib
import runpy
import sys


def plain(items, start=0):
    for x in items:
        start = start + x
    return start


builtins.sum = plain
script = pathlib.Path(sys.argv[1]).resolve()
sys.argv = [str(script), *sys.argv[2:]]
sys.path.insert(0, str(script.parent))
runpy.run_path(str(script), run_name='__main__')
