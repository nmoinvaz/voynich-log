"""Text hash and drift of T505 runs on A at seed 455 under the caller's hash seed, to find why t505.json's drift differs.
Usage: PYTHONHASHSEED=N python3.14 -P -s -B t1072_hashseed.py REPO BIBLES WORK DL"""
import hashlib, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t505_word_chart as T  # noqa: E402

T.mx.setup(sys.argv[1], sys.argv[4])
for L in "AB":
    T.W.V[L] = T.SC.structure(L); T.W.TV[L] = T.T4.measures(T.W.V[L], T.T4.SEED)
    T.W.TAB[L] = T.TW.table(T.SC.words(T.W.V[L]))
rows_a, shown = T.U.unfitted(T.W.TAB["A"], T.CHART)
T.W.LINK["A"] = rows_a, shown
for k in (0, 1):
    x = T.run(("A", k, T.SEEDS[0]))
    rho, p = x["r"]["drift"]
    print(f"k {k}: text {hashlib.sha256(T.U.dumps(x['T']).encode()).hexdigest()[:12]} rho {rho!r} p {p!r}")
