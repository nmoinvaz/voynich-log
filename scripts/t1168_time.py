"""Times one small step of T662's gate on ZL3b. Prints seconds only.
Usage: python3.14 -I -B t1168_time.py REPO DL"""
import sys, time
from pathlib import Path
from random import Random

repo, dl = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
sys.argv = [sys.argv[0], str(repo), str(dl / "bible"), str(here), str(dl)]
t0 = time.time()
import t662_turn as t  # noqa: E402

pairs = t.pairs_of(t.load("ZL3b", repo, dl))
rows = t.classes(pairs)["turned"]
upper, lower, pools = [r[1] for r in rows], [r[2] for r in rows], t.pools_of(rows)
t1 = time.time()
rng = Random(1)
for _ in range(1000):
    t.hits(upper, t.draw(lower, pools, rng))
t2 = time.time()
for _ in range(20):
    t.plant(upper, t.draw(lower, pools, rng), pools, 4, rng)
t3 = time.time()
print(f"import and load {t1 - t0:.2f} s, 1,000 draws {t2 - t1:.3f} s, 20 plants of 4 hits {t3 - t2:.2f} s")
