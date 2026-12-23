"""T1523 entry point: run a t1523 module from scripts/ under python -I -B."""
import runpy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
module = sys.argv.pop(1)
runpy.run_path(str(Path(__file__).resolve().parent / f"{module}.py"), run_name="__main__")
