"""T1778: gate, score and graph. Prints each step's exit code and each output's SHA-256.
Usage: python3.14 -B -s scripts/t1778_chain.py"""
import hashlib, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "results/t1778"


def main():
    for step in ("t1778_gate.py", "t1778_score.py", "t1778_graph.py"):
        p = subprocess.run([sys.executable, "-B", "-s", str(HERE / step)], capture_output=True, text=True)
        print(step, "exit", p.returncode)
        if p.returncode: sys.exit(p.stderr[-2000:])
    for f in sorted(OUT.iterdir()):
        if f.suffix in (".json", ".svg") or f.name in ("gate.md", "score.md"):
            print(hashlib.sha256(f.read_bytes()).hexdigest()[:16], f.name)


if __name__ == "__main__":
    main()
