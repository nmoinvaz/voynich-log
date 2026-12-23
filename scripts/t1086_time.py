"""T1086: time one T576 arm text (times only, no values). Same argv and environment as T576."""
import sys, time
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))


def lap(label, t0): print(f"{label} {time.time() - t0:.1f} s", flush=True)


t0 = time.time()
import t576_open_concentration as A  # noqa: E402
A.V.setup(); A.silence()
lap("import and setup", t0)
job = ("r_beta1", "B", 860)
t0 = time.time(); T, truth = A.generate(job); lap("generate", t0)
t0 = time.time(); A.Y.read(job, T, truth); lap("read", t0)
t0 = time.time(); A.V.voynich("B"); lap("voynich B", t0)
t0 = time.time(); A.V.measure(T, "B"); lap("measure", t0)
mods = sorted(Path(m.__file__).name for m in list(sys.modules.values())
              if getattr(m, "__file__", None) and Path(m.__file__).parent == HERE)
print("chain", " ".join(mods))
print("numpy", "numpy" in sys.modules)
