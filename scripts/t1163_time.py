"""Time one small step of T631: T375's excess test with 25 of 500 draws on ZL ends. Prints seconds only."""
import random
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
start = time.perf_counter()
from t631_forms import read, t375  # noqa: E402

lines = read()
loaded = time.perf_counter()
t375.side(t375.tokens(lines["ZL3b"], "end"), random.Random(0), 25)
print(f"load {loaded - start:.2f} s, 25 draws {time.perf_counter() - loaded:.2f} s")
