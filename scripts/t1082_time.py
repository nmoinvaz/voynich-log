"""Time one small step of T551: setup, one text made and one scored. Prints times only.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t1082_time.py REPO BIBLES WORK DL OUTDIR SLOTDL"""
import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
t0 = time.time()
import t551_a_same_deck as T  # noqa: E402

T.C.setup(); T.E.T8.edits = T.E.edits
Q, M = T.Q, T.M
Q.TEXTS["bible"] = Q.units(Q.cipher_letters(Q.vx.bible("Latin"))[:Q.LETTERS])
Q.MODELS.update(Latin=(M.F.TRI, M.F.BI, M.F.ALPHA, M.R.QUAD, M.R.CTX3))
t1 = time.time(); print(f"setup {t1 - t0:.1f} s", flush=True)
text = T.make("bible", .3, 999)[0]
t2 = time.time(); print(f"one text made {t2 - t1:.1f} s", flush=True)
T.K533.measure(text)
print(f"one text measured {time.time() - t2:.1f} s")
