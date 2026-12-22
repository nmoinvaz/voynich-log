"""T650, after the run: do open solves on T535 return the stored scores the margins are taken on? T642 reran T580 cells only.
Writes OUTDIR/check.jsonl. Usage (as t650.py): t650_check.py REPO BIBLES WORK DL OUTDIR"""
import json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t650 as T  # noqa: E402

JOBS = [("t535", "mdl", 0, "open"), ("t535", "c10", 1, "open")]  # c10 seed 1 has the largest gap

if __name__ == "__main__":
    args = tuple(Path(sys.argv[i]).resolve() for i in (1, 2, 4)); out = Path(sys.argv[5]).resolve()
    with ProcessPoolExecutor(len(JOBS), initializer=T.init, initargs=(args,)) as ex, open(out / "check.jsonl", "w") as f:
        T.init(args)
        for r in ex.map(T.solve, JOBS):
            f.write(json.dumps(r) + "\n"); f.flush()
            ok = abs(r["ts"] - r["found_ts"]) < 1e-9
            print(f"{'pass' if ok else 'FAIL'} | {r['text']} {r['arm']} {r['seed']} | rerun {r['ts']:.10f} against {r['found_ts']:.10f} | objective {r['obj']:.6f}, reads {r['acc']:.4f}, {r['seconds']:.0f}s", flush=True)
