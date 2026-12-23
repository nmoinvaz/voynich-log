"""Time T505's setup and one k 0 run per layout, printing seconds only. Usage: t1072_time.py REPO BIBLES WORK DL"""
import sys, time
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t505_word_chart as T  # noqa: E402

start = time.time()
T.mx.setup(sys.argv[1], sys.argv[4])
for L in "AB":
    T.W.V[L] = T.SC.structure(L); T.W.TV[L] = T.T4.measures(T.W.V[L], T.T4.SEED)
    T.W.TAB[L] = T.TW.table(T.SC.words(T.W.V[L]))
rows_a, shown = T.U.unfitted(T.W.TAB["A"], T.CHART)
on_b = {g: [r for r, p in enumerate(T.W.TAB["B"][0]) if (p[0] if p else "empty") == h] for g, (h, _) in shown.items()}
T.W.LINK["A"] = rows_a, shown
T.W.LINK["B"] = {g: r for g, r in on_b.items() if r}, None
print(f"setup {time.time() - start:.1f} s", flush=True)
for L in "AB":
    start = time.time(); T.run((L, 0, T.SEEDS[0]))
    print(f"run {L} {time.time() - start:.1f} s", flush=True)
