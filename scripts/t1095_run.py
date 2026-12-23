"""Run one committed T677 script unchanged, in one process, writing to results/t1095/replay.
Usage: t1095_run.py prep|gate|score"""
from pathlib import Path
import sys

HOME = Path.home()
HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "results/t1095/replay"
REPO = HOME / "Source/voynich-research"
DL = HOME / "Source/voynich-log/dl"
ARGS = [str(REPO), str(DL / "bible"), "/private/tmp/claude-501/t1095-work", str(DL)]


class Serial:
    def __init__(self, workers):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def submit(self, fn, *args):
        value = fn(*args)
        return type("Done", (), {"result": lambda self: value})()


step = sys.argv[1]
sys.argv = [f"t677_{step}.py", *ARGS]  # repeat_screen reads these at import
sys.path.insert(0, str(HERE))
if step == "prep":
    import t677_prep
    t677_prep.main(REPO, DL / "bible", DL, OUT / "paras.json")
else:
    import t677_gate
    t677_gate.ROOT = OUT
    t677_gate.ProcessPoolExecutor = Serial
    if step == "gate":
        t677_gate.main(REPO, DL)
    else:
        import t677_score
        t677_score.ROOT = OUT
        t677_score.ProcessPoolExecutor = Serial
        t677_score.main(REPO, DL / "bible", DL)
