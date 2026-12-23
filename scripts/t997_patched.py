"""T997, outside the verdict: t997_step.py with quote-only copies of the files PyPy 3.11 rejects.
Usage: PYTHONHASHSEED=0 PYTHON -s -P -B t997_patched.py NAME OUTDIR"""
import importlib.abc, importlib.util, runpy, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
PATCHED = {"t286_near_pen", "t289_fuse", "t467_walk_junction"}


class Patched(importlib.abc.MetaPathFinder):
    def find_spec(self, name, path, target=None):
        if name in PATCHED:
            return importlib.util.spec_from_file_location(name, HERE / f"t997_{name}.py")


sys.meta_path.insert(0, Patched())
sys.argv = [str(HERE / "t997_step.py"), *sys.argv[1:]]
runpy.run_path(sys.argv[0], run_name="__main__")
