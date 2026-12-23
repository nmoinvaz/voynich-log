"""Run T899's gate or score unchanged, with the output folder moved."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
step, out = sys.argv.pop(1), Path(sys.argv.pop(1)).resolve()
import t899_gate as g

g.OUT = out
if step == "gate":
    if not g.gate():
        raise SystemExit(2)
else:
    import t899_score
    t899_score.main()
