"""Run T929's gate or score unchanged, with its output folder set to results/t1134/replay."""
from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
phase = sys.argv.pop(1)
import t929_gate

t929_gate.OUT = HERE.parent / "results/t1134/replay"
if phase == "gate":
    t929_gate.gate()
elif phase == "score":
    runpy.run_path(str(HERE / "t929_score.py"), run_name="__main__")
else:
    raise SystemExit("phase must be gate or score")
