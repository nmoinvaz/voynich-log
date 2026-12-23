"""T1575: T646's runner with only the file served in ZL's place swapped.
Usage: t1575_run.py FG|CD|repro REPO BIBLES WORK DL OUTDIR [JOB ...]
repro makes T630's zl/repro.json, which the served reading's T630 job reads."""
import runpy, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
import t646_run as R  # noqa: E402
import t1575_map as M  # noqa: E402

source, args = sys.argv[1], sys.argv[2:]
if source == "repro":
    repo, outdir = Path(args[0]).resolve(), Path(args[4]).resolve()
    outdir.mkdir(parents=True, exist_ok=True)
    sys.argv = [str(HERE / "t630_alternation.py")] + args[:4] + [str(outdir), "repro"]
    R.swap(repo / R.ZL)
    runpy.run_path(sys.argv[0], run_name="__main__")
else:
    R.gc_file = lambda dl, out, inside=False: M.serve(dl, source, out, inside)
    sys.argv = [str(HERE / "t646_run.py")] + args[:5] + ["GC"] + args[5:]
    R.main()
