"""Run every T1602 step under PYTHONHASHSEED 0 to 4 and check the output bytes agree."""
import hashlib
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/t1602"
STEPS = (("selftest", None), ("survey", "survey.txt"), ("control", "control.txt"),
         ("score", "score.txt"), ("graph", None))
FILES = ("survey.txt", "control.txt", "score.txt", "null.json", "hand1_null.svg")


def main():
    log, first, same = [], None, True
    for seed in range(5):
        env = {**os.environ, "PYTHONHASHSEED": str(seed)}
        for step, target in STEPS:
            run = subprocess.run([sys.executable, "-B", "-s", f"scripts/t1602_{step}.py"],
                                 cwd=ROOT, env=env, capture_output=True, check=False)
            log.append(f"seed {seed} t1602_{step}.py exit {run.returncode}")
            if run.returncode:
                sys.exit(run.stderr.decode())
            if target:
                (OUT / target).write_bytes(run.stdout)
        digests = {f: hashlib.sha256((OUT / f).read_bytes()).hexdigest() for f in FILES}
        first = first or digests
        same = same and digests == first
    log += [f"{digest}  {name}" for name, digest in first.items()]
    log.append(f"byte-identical across seeds: {'yes' if same else 'NO'}")
    (OUT / "run.txt").write_text("\n".join(log) + "\n")
    print("\n".join(log[-7:]))
    sys.exit(0 if same else 1)


main()
