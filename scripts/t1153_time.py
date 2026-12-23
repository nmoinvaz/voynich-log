"""T1153: time one T516 control cell (Latin, free runs); prints seconds only.
Usage: t1153_time.py REPO BIBLES WORK DL OUT"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vx  # noqa: E402
import t516_abugida_groups as t  # noqa: E402

vx.setup(Path(sys.argv[1]).resolve(), Path(sys.argv[4]).resolve())
start = time.time()
t.analyse([t.tokenize(w) for w in t.render("Latin", "free")])
print(f"{time.time() - start:.1f} s")
