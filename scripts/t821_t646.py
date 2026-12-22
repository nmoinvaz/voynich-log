"""T821: T646's jobs one at a time, with every open of ZL3b-n.txt answered by the chosen reading's file.

Usage: t821_t646.py REPO BIBLES WORK DL OUTDIR ZL3b|IT2a JOB [JOB ...]
Same child command as t646_run.main for reading ZL; only the target file differs. A failed job keeps its log and exit code.
"""
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
repo, bib, work, dl, outdir, name, *jobs = sys.argv[1:]
outdir = Path(outdir).resolve()
outdir.mkdir(parents=True, exist_ok=True)
target = Path(dl).resolve() / "ivtff" / f"{name}-n.txt"
for job in jobs:
    t = time.time()
    cmd = [sys.executable, "-B", "-P", "-s", str(HERE / "t646_run.py"), repo, bib, work, dl, str(outdir), "ZL", "--child", job, str(target)]
    with open(outdir / f"{job}.out", "w") as o, open(outdir / f"{job}.log", "w") as e:
        rc = subprocess.run(cmd, stdout=o, stderr=e).returncode
    line = f"{job} {name} exit {rc} {time.time() - t:.0f}s"
    with open(outdir / "runs.log", "a") as h:
        print(line, file=h)
    print(line, flush=True)
