"""Time one T580 text (generate, score, read back); prints seconds only.
Usage (from the worktree root): PYTHONHASHSEED=0 python3 -P -s -B scripts/t983_time.py OUTDIR"""
import contextlib, io, os, sys, time
from pathlib import Path

out = Path(sys.argv[1]).resolve(); out.mkdir(parents=True, exist_ok=True)
home, scripts = os.path.expanduser("~/Source"), Path(__file__).resolve().parent
dl = f"{home}/voynich-log/dl"
sys.argv = ["t580", f"{home}/voynich-research", f"{dl}/bible", str(scripts), dl, str(out), dl, "time"]
sys.path.insert(0, str(scripts))
with contextlib.redirect_stdout(io.StringIO()):
    import t580_soft_cap_run_on as S
    t = time.time(); S.setup(str(out)); a = time.time() - t
    t = time.time(); S.run(((.25, "B", .05, 480), ".")); b = time.time() - t
print(f"setup {a:.1f} s, one text {b:.1f} s")
