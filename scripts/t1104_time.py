"""T1104: time 500 exchange draws per section of T765's main test. Prints seconds and counts only.

Usage: t1104_time.py REPO BIBLES DL"""
import sys
import time
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parent))
start = time.time()
import t765_len as T  # noqa: E402

pairs = T.load(Path(sys.argv[1]), "ZL3b")
print(f"import and load {time.time() - start:.2f} s")
for s in T.SECTIONS:
    t = T.build([p for p in pairs if p[0] == s], 1)
    rng = Random(1)
    start = time.time()
    for _ in range(500):
        t.total(t.draw(rng))
    print(f"{s}: {t.n} pairs, 500 draws {time.time() - start:.2f} s")
