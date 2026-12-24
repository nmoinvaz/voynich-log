"""T1774: the whole chain, gate to graph. Prints each step's exit code and each output's SHA-256.
Usage: python3.14 -B -s scripts/t1774_chain.py WORKDIR"""
import hashlib, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "results/t1774"


def main():
    for step in (["t1774_gate.py"], ["t1774_run.py", sys.argv[1]], ["t1774_score.py"], ["t1774_graph.py"]):
        p = subprocess.run([sys.executable, "-B", "-s", str(HERE / step[0]), *step[1:]], capture_output=True, text=True)
        print(step[0], "exit", p.returncode)
        if p.returncode: sys.exit(p.stderr[-2000:])
    for f in sorted(OUT.rglob("*")):
        if f.is_file() and f.suffix in (".json", ".jsonl", ".svg") or f.name in ("gate.md", "score.md"):
            print(hashlib.sha256(f.read_bytes()).hexdigest()[:16], f.relative_to(OUT))


if __name__ == "__main__":
    main()
