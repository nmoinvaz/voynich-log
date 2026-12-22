"""T844 reproduction gate: rerun T618's lattice baseline on the tune cipher only.

T580 B, arm L, seeds 0..2, the unmodified solver/ binary, through t618_solve.py's
own job(). Mirrors t618_solve.py's arms phase but scoped to t580 so the held-out
ciphers are never touched before the new method is frozen.

Usage (env as t618_solve.py):
  t844_gate.py REPO BIBLES WORK DL OUTDIR WORKERS MOVES RESTARTS
"""
import json, statistics, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mx  # noqa: E402
import t618_solve as L  # noqa: E402

S, H, O = L.S, L.H, L.O
CELLS = [("t580", "L", s) for s in L.SEEDS]


def run():
    (od / "arms.jsonl").write_text("")
    with ProcessPoolExecutor(min(workers, len(CELLS)), initializer=H.init, initargs=(H.ARGS, S.MOVES, S.RESTARTS)) as ex, open(od / "arms.jsonl", "a") as f:
        for r in ex.map(L.job, CELLS):
            f.write(json.dumps(r) + "\n"); f.flush()
            print(f"{r['text']} {r['arm']} seed {r['seed']}: acc {r['acc']:.3f} split {r['split_start']:.3f} -> {r['split_match']:.3f} {r['seconds']:.0f}s", file=sys.stderr, flush=True)
    rows = S.load(od / "arms.jsonl")
    med = statistics.median(r["acc"] for r in rows)
    print(f"t580 L median accuracy: {med:.3f} (T618 published ~.116)")
    return rows, med


if __name__ == "__main__":
    argv = sys.argv[1:]
    repo, bib, dl, od = Path(argv[0]).resolve(), Path(argv[1]).resolve(), Path(argv[3]).resolve(), Path(argv[4]).resolve()
    workers = int(argv[5]) if len(argv) > 5 else 3
    S.MOVES = int(argv[6]) if len(argv) > 6 else 1000000
    S.RESTARTS = int(argv[7]) if len(argv) > 7 else 128
    H.ARGS = (repo, bib, dl); O.ARGS = H.ARGS; od.mkdir(parents=True, exist_ok=True); mx.setup(str(repo), str(dl))
    assert S.RUST, "set VOYNICH_ANNEAL"
    ctl = json.loads((od / "control.json").read_text())
    assert all(r["passed"] for r in ctl["controls"]), "a control failed first"
    rows, med = run()
    sys.exit(0 if abs(med - 0.116) < 0.05 else 2)