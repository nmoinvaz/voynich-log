"""T1127: time 5 null draws of T406 on ZL; prints only times. Usage: t1127_time.py REPO BIBLES WORK DL"""
import sys, time, random
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
t = time.time()
import t406_fragments as m  # noqa: E402
L = m.lines(Path(sys.argv[1]) / "voynich_20261028/data/ZL3b-n.txt"); print("import+load %.1fs" % (time.time() - t))
m.NPERM = 5; t = time.time(); m.test(L, random.Random(0)); print("5 draws %.1fs" % (time.time() - t))
