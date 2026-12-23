"""T1235: time one small step of T802's audit (imports plus one IT2a load) without printing any result.
Also writes the modules T802 loads from scripts/.
Usage: t1235_time.py REPO BIBLES SCRIPTS DL MODULES_OUT"""
import sys
import time
from pathlib import Path

t0 = time.perf_counter()
SCRIPTS = Path(sys.argv[3]).resolve()
sys.path.insert(0, str(SCRIPTS))
import t434_load  # noqa: E402,F401
from t328_gap_junction import lines  # noqa: E402
from t418c_short_line_end import full_lines  # noqa: E402,F401

lines(Path(sys.argv[4]) / "ivtff" / "IT2a-n.txt")
print(f"imports plus one IT2a load: {time.perf_counter() - t0:.2f} s")
used = sorted({Path(f).name for f in (getattr(m, "__file__", None) for m in list(sys.modules.values()))
               if f and Path(f).resolve().parent == SCRIPTS} - {Path(__file__).name})
Path(sys.argv[5]).write_text("".join(f"{n}\n" for n in used))
