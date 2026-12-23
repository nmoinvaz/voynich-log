import sys, time
from pathlib import Path
t0 = time.time()
repo, dl, scripts = sys.argv[1], sys.argv[4], sys.argv[5]
sys.path.insert(0, scripts)
import mx, t452_mix as M
mx.setup(repo, dl)
ctx = M.load(dl + "/bible")
V = {L: M.SC.structure(L) for L in "AB"}; lay = M.layouts(V)
t1 = time.time()
s = M.stream_of("Italian_0.5", None, None, None, 452, ctx)
for L in "AB":
    T = M.pour(s, L, lay, "Italian_0.5"); M.T448.measures(T, M.T448.SEED); M.bigrams(T)
print(f"load {t1 - t0:.1f} s, one text in both layouts {time.time() - t1:.1f} s")
