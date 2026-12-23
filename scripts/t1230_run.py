"""Run scripts/t783_comments.py with its output folder moved to results/t1230/replay."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t783_comments as t783

t783.OUT = HERE.parent/"results"/"t1230"/"replay"
t783.audit(Path(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else "")
