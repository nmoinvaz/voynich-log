"""T1186: run the unchanged t789_pairs.py with its output folder moved to results/t1186/replay.

Usage: t1186_run.py REPO BIBLES SCRIPTS DL [pair|archive]
"""
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
import t789_pairs as old  # noqa: E402

old.out = here.parent/"results/t1186/replay"
old.out.mkdir(parents=True, exist_ok=True)
old.run(Path(sys.argv[4]), sys.argv[5] if len(sys.argv) > 5 else "")
