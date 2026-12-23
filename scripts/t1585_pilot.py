"""T1585 timing pilot: one batch of 20 bases on ZL3b V0 pooled, never the observed statistic.
Usage: t1585_pilot.py DL_DIR OUT_FILE"""
import platform, random, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t790_phrase as t790

pages = t790.load(Path(sys.argv[1]) / "ivtff" / t790.FILE["ZL3b"])
streams = [t790.stream(p[2]) for p in pages]
start = time.perf_counter()
t790.bases(streams, random.Random(816000))
batch = time.perf_counter() - start
Path(sys.argv[2]).write_text(f"Python {platform.python_version()}, {platform.machine()}\nSeconds per pooled batch {batch:.3f}\n")
print(f"{batch:.3f}")
