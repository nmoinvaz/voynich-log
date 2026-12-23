"""Time one control job (p_h 0, seed 680, B) of t563. Same arguments as t563_inner_lift_rerun.py."""
import os, sys, time
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
t0 = time.time()
import t563_inner_lift_rerun as X
X.C.setup()
words = X.SC.words(X.SC.structure("B"))
total, last = X.E.collections.Counter(g for w in words for g in w), X.E.collections.Counter(w[-1] for w in words)
X.setup(sorted(g for g in total if 2 * last[g] >= total[g]), {})
t1 = time.time()
x, truth = X.make(("B", 0.0, 680))
t2 = time.time()
X.read(x, truth, "B", 680)
print(f"setup {t1 - t0:.1f}s generate {t2 - t1:.1f}s read {time.time() - t2:.1f}s")
print("solver modules:", [m for m, v in sys.modules.items() if "anneal" in m or "solver" in m])
