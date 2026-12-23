"""Times one gate cell of T787 (pooled, base 1) and prints only the seconds. Usage: t1185_time.py IVTFF_DIR"""
import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t787_sheet as t  # noqa: E402

t0 = time.perf_counter()
t.gate(t.sheets(*t.load(Path(sys.argv[1]) / "ZL3b-n.txt")), 1, t.CELLS["pooled"])
print(f"{time.perf_counter() - t0:.4f} s")
