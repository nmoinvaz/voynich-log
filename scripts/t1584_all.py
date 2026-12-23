"""T1584: run the check and every producer, then compare the two passes byte for byte."""
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "results/t1584"
sys.path.insert(0, str(ROOT / "scripts"))

SLOW = ["t095_100_battery", "t101_104"]
ALL = ["t063_two_processes", "t066_stream", "t075_s_d", "t076_m_n", "t077_surplus",
       "t086_087_line_shape", "t091_page_tradeoff", *SLOW]


def run(args, seed, path):
    env = dict(os.environ, PYTHONHASHSEED=str(seed))
    start = time.time()
    done = subprocess.run([sys.executable, "-B", "-s", "scripts/t1584_run.py", *args], cwd=ROOT, env=env,
                          capture_output=True, text=True)
    path.write_text(done.stdout, encoding="utf-8")
    note = done.stderr.strip().replace(str(Path.home()), "~")
    line = f"{' '.join(args)} seed {seed}: exit {done.returncode}; {note.splitlines()[-1] if note else ''}"
    print(line, f"({time.time() - start:.1f}s)", flush=True)
    return line


def main():
    (OUT / "raw").mkdir(parents=True, exist_ok=True)
    log = [run(["check"], 0, OUT / "check.txt")]
    for name in ALL:
        for reading in ("logged", "committed"):
            for ranks in ("original", "average"):
                for seed in range(1 if name in SLOW else 5):
                    path = OUT / "raw" / f"{reading}_{ranks}_{name}_seed{seed}.txt"
                    log.append(run([reading, ranks, name], seed, path))
                    if name in SLOW:
                        again = OUT / "raw" / f"{reading}_{ranks}_{name}_seed1.txt"
                        log.append(run([reading, ranks, name], 1, again))
    (OUT / "run.log").write_text("\n".join(log) + "\n", encoding="utf-8")


main()
