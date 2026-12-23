"""T1152: times one of T506's walks and prints seconds only. Usage: t1152_time.py REPO BIBLES WORK DL"""
import sys, time
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t506_quire_stock as Q  # noqa: E402

t0 = time.time(); Q.setup(sys.argv[1], sys.argv[4]); t1 = time.time()
Q.walk(("A", 0, Q.SEEDS[0])); t2 = time.time()
Q.walk(("B", 0, Q.SEEDS[0])); t3 = time.time()
print(f"setup {t1 - t0:.1f} s, walk A {t2 - t1:.1f} s, walk B {t3 - t2:.1f} s")
