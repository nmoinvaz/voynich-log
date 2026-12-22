"""Time setup, one T524 text, reader and score, printing no result.
Usage: PYTHONHASHSEED=0 ... t986_time.py REPO BIBLES WORK DL OUTDIR"""
import sys, time
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
t0 = time.time()
import t524_one_cipher as X  # noqa: E402

X.R.setup(); print(f"setup {time.time() - t0:.1f} s")
t = time.time(); X.control(("A", 550)); print(f"one A reader {time.time() - t:.1f} s")
t = time.time(); X.score(("B", 550)); print(f"one B text and score {time.time() - t:.1f} s")
