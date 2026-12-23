"""T1161. Time the synthetic controls of T623 and print the seconds only."""
import contextlib, io, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
# the old imports read REPO BIBLES SCRIPTS DL from sys.argv when loaded
import t623_labels as old

t = time.perf_counter()
with contextlib.redirect_stdout(io.StringIO()):
    old.controls(False)
print(f"controls {time.perf_counter() - t:.1f} s")
