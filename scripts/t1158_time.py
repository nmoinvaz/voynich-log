"""T1158: time one small step of T596 without printing any result. Usage as t596_cut_coupling.py: REPO BIBLES WORK DL OUTDIR SLOTDL"""
import random, sys, time
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
t0 = time.time()
import t596_cut_coupling as C  # noqa: E402

pages = C.T94.load(Path(sys.argv[5]).resolve())
base = C.T94.flat(pages["Voynich B"])
t1 = time.time()
s = C.cuts(base)
cp = C.at_cut(v[0] for v in s.values())
rnd = random.Random(0)
for _ in range(20): C.excess(rnd.choices(cp, k=len(cp)), rnd, C.DRAW_SHUFFLES)
t2 = time.time()
print(f"load {t1 - t0:.1f} s, 20 bootstrap samples {t2 - t1:.2f} s")
for m in list(sys.modules.values()):
    f = getattr(m, "__file__", None)
    if f and "/Source/" in f: print("module", f)
