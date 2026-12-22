"""T604 diagnosis 2: exact singleton weights against simulation. Usage as t604_label_oneoffs.py."""
import sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx
from t599_name_syllables import load, pools, Pool
repo, dl = Path(sys.argv[1]).resolve(), Path(sys.argv[4]).resolve()
vx.setup(repo, dl)
labels, running, _ = load(repo / "voynich_20261028/data/ZL3b-n.txt")
pool = Pool(pools(running)[0]); n, N = 964, len(pool.words)
q = 1 - (n - 1) / (N - 1)
w = {t: c * (n / N) * q ** (c - 1) for t, c in pool.count.items()}
tot = sum(w.values())
print("expected singleton types", tot, "found share", sum(v for t, v in w.items() if pool.count[t] > 1) / tot)
print("mean length", sum(v * len(t) for t, v in w.items()) / tot)
