"""T1117: time T705's load and 500 exchange draws for ZL3b. Usage: t1117_time.py REPO BIBLES SCRIPTS DL OUT"""
import sys
import time
from pathlib import Path
from random import Random

sys.argv = sys.argv[:5] + ["fixture"]
sys.path.insert(0, str(Path(__file__).resolve().parent))
start = time.time()
import t705_break as B  # noqa: E402

dl = Path(sys.argv[4])
print(f"import {time.time() - start:.2f} s")
start = time.time()
by = B.strata(B.breaks(B.paragraphs(dl / "ivtff" / "ZL3b-n.txt")))
print(f"load and breaks {time.time() - start:.2f} s, {sum(len(a) for a, _ in by.values())} breaks")
B.DRAWS = 500
start = time.time()
B.null_of(by, Random(705))
print(f"500 draws {time.time() - start:.2f} s")
