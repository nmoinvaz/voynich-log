"""T328's gap-pair z at 50 permutations, seed 328. Usage: t982_smoke50.py TRANSCRIPTION"""
import random
import sys
from pathlib import Path

src = Path(sys.argv[1]).expanduser()
sys.argv[1:] = ["."] * 4  # vx's imports read four arguments at load
sys.path.insert(0, str(Path(__file__).parent))
import t328_gap_junction as t  # noqa: E402

t.NPERM = 50
gap = [p for p in t.pairs(t.lines(src)) if p[0] == "gap"]
print(f"gap pairs {len(gap)}, z at 50 permutations {t.z(gap, random.Random(t.SEED)):.2f}")
