"""T1135: time one small step of T387 (one text, one L) without printing any measure.
Usage: t1135_time.py REPO BIBLES - DL -  (T387's own argv: its imports read sys.argv when loaded)"""
import random, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t387_runon_rhyme as t387  # noqa: E402

repo, dl = Path(sys.argv[1]).resolve(), Path(sys.argv[4]).resolve()
t0 = time.perf_counter()
shape = t387.voynich_paras(repo / t387.FILES["ZL"])[0]
t387.regimen_lines(dl)
t1 = time.perf_counter()
t387.test(shape, 2, random.Random(f"{t387.SEED}Voynich ZL2"))
t2 = time.perf_counter()
print(f"load {t1 - t0:.1f} s, one test() on Voynich ZL L=2: {t2 - t1:.1f} s")
