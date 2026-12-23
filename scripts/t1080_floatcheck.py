"""Recompute the five t563.json floats that differ. Same arguments as t563_inner_lift_rerun.py; run under one Python version."""
import json, multiprocessing, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t563_inner_lift_rerun as X

def main():
    OUT = Path(sys.argv[5]); OUT.mkdir(parents=True, exist_ok=True)
    X.C.setup()
    words = X.SC.words(X.SC.structure("B"))
    total, last = X.E.collections.Counter(g for w in words for g in w), X.E.collections.Counter(w[-1] for w in words)
    final = sorted(g for g in total if 2 * last[g] >= total[g])
    old = json.loads((Path(__file__).resolve().parent.parent / "results/t563/t563.json").read_text())
    for L in "AB": X.T.VOY[L] = {**old["voynich"][L], "words": X.SC.words(X.SC.structure(L))}
    got = {("voynich", "A", "t448", "reset"): X.R.measure(X.U.V["A"])["t448"]["reset"]}
    jobs = {("A", 0.0, 780): ("R", "edge"), ("A", 0.0, 783): ("reset",), ("B", 0.2, 783): ("reset",)}
    with multiprocessing.get_context("spawn").Pool(1, X.setup, (final, X.T.VOY, OUT)) as pool:
        for job, x in pool.imap(X.run, list(jobs)):
            for k in jobs[job]: got[("runs", f"{job[0]}|{job[1]}|{job[2]}", "t448", k)] = x["t448"][k]
    print(sys.version.split()[0])
    for path, v in got.items():
        was = old
        for p in path: was = was[p]
        print(" ".join(path), "logged", repr(was), "now", repr(v), "same" if v == was else "DIFFERS")


if __name__ == "__main__": main()
