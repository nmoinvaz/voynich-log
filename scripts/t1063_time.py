"""T1063: time one small step of each T458 stage without printing any result. Usage: t1063_time.py DL"""
import random, sys, time
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t458_features as F  # noqa: E402
import t458_selfcite as SELF  # noqa: E402
from sklearn.ensemble import RandomForestClassifier  # noqa: E402


def timed(label, fn):
    t = time.perf_counter(); fn(); print(f"{label}: {time.perf_counter() - t:.2f} s")


dl = Path(sys.argv[1])
timed("generator, 1 seed of 2,800 lines", lambda: SELF.generate(dl, 1, 2800))
text = F.clean(F.corpus(dl)["Gibberish - DC_18"])[0]
timed("measure table, 1 text, 100 draws", lambda: F.table(text, 458))
rnd = np.random.default_rng(0); X, y = rnd.random((112, 42)), rnd.random(112) < .66
timed("forest fit, 2,000 trees on random rows", lambda: RandomForestClassifier(2000, max_features=6, random_state=0, n_jobs=1).fit(X, y))
