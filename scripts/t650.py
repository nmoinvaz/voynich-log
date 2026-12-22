"""T650: the best key that keeps every true letter, found by annealing only the units with no true letter. Plan: results/t650/plan.md.
T642's loading and scoring, unchanged. Usage (VOYNICH_ANNEAL, VOYNICH_ORDER=5, VOYNICH_INIT_NOISE=0.001 set):
  t650.py REPO BIBLES WORK DL OUTDIR WORKERS control|cells"""
import json, os, random, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t642 as M  # noqa: E402

S, H = M.S, M.H
T642 = M.RESULTS / "t642/scores.jsonl"
ARMS = ("mdl", "a", "b3", "b10", "c3", "c10")
CELLS = [(t, a, s) for t in M.TEXTS for a in ARMS for s in M.SEEDS]
SIX = [("t580", a, 0) for a in ARMS]  # the cells with T642's fallback key
CONTROLS = [("t580", "true", 0, "pinned"), ("t580", "mdl", 0, "open")] + [c + ("pinned",) for c in SIX]


def solve(job):
    """One solve of a cell's stream with T610's seed: 'pinned' fixes every unit that has a true letter, 'open' fixes none."""
    text, arm, seed, mode = job; t0 = time.time(); b = M.build((text, arm, seed))
    best, _, bare, info = M.best_keys(b)
    pinned = {i: c for i, c in enumerate(best) if i not in bare} if mode == "pinned" else {}
    S.MOVES, S.RESTARTS = (0, 1) if len(pinned) == len(best) else (1_000_000, 128)  # the solver cannot anneal with nothing free
    rnd = random.Random(f"587-{text}-{'true' if arm == 'true' else 'mdl'}-{seed}")
    per, K, Sh = S.solve(b["seq"], [-1] * len(b["seq"]), b["lm"], rnd, False, fixed=pinned)
    assert all(K[i] == c for i, c in pinned.items())
    ts, obj = M.scored(b, K, Sh); assert abs(ts - per) < 1e-9
    st = b["stored"]["score"]
    row = dict(text=text, arm=arm, seed=seed, mode=mode, windows=b["nsc"], keyed=len(best), free=len(best) - len(pinned), free_tokens=info["no_truth_tokens"],
               moves=S.MOVES, restarts=S.RESTARTS, found_ts=st, found_acc=b["stored"]["acc"], ts=per, obj=obj, acc=M.accuracy(b, K), key=K,
               seconds=round(time.time() - t0, 1))
    M.done(b)
    return row


def t642():
    return {(r["text"], r["arm"], r["seed"]): r for r in map(json.loads, open(T642))}


def controls(rows):
    """The issue's three controls, each as (name, cell, value, bar, passed)."""
    old = t642(); out = []
    for r in rows:
        o = old[r["text"], r["arm"], r["seed"]]
        if r["arm"] == "true":
            gap = abs(r["ts"] - o["best_ts"]) / abs(o["best_ts"])
            out.append(("true splits pinned, within .1% of T642's best key, reads >= .98", f"{r['text']} {r['arm']} {r['seed']}",
                        f"gap {gap:.4%}, reads {r['acc']:.4f}", gap <= .001 and r["acc"] >= .98))
        elif r["mode"] == "open":
            out.append(("nothing pinned returns the stored solve_score to 1e-9", f"{r['text']} {r['arm']} {r['seed']}",
                        f"{r['ts']:.10f} against {r['found_ts']:.10f}", abs(r["ts"] - r["found_ts"]) < 1e-9))
        else:
            out.append(("pinned key not below T642's fallback key", f"{r['text']} {r['arm']} {r['seed']}",
                        f"pinned {r['ts']:.6f}, fallback {o['fallback_ts']:.6f}", r["ts"] >= o["fallback_ts"]))
    return out


def init(args):
    M.init(args); H.ARGS = args


if __name__ == "__main__":
    repo, bib, dl, od, workers, phase = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5]).resolve(), int(sys.argv[6]), sys.argv[7]
    args = (repo, bib, dl); init(args); od.mkdir(parents=True, exist_ok=True)
    assert S.RUST and os.environ.get("VOYNICH_ORDER") == "5" and os.environ.get("VOYNICH_INIT_NOISE") == "0.001"
    if phase == "control":
        jobs = CONTROLS
    else:
        rows = [json.loads(l) for l in open(od / "control.jsonl")]
        assert all(c[3] for c in controls(rows)), "a control failed"
        jobs = [c + ("pinned",) for c in CELLS if c not in SIX]
    with ProcessPoolExecutor(workers, initializer=init, initargs=(args,)) as ex, open(od / f"{phase}.jsonl", "w") as f:
        for r in ex.map(solve, jobs):
            f.write(json.dumps(r) + "\n"); f.flush()
            print(f"{r['text']} {r['arm']} seed {r['seed']} {r['mode']}: free {r['free']}/{r['keyed']}, score {r['ts']:.4f} found {r['found_ts']:.4f}, "
                  f"reads {r['acc']:.3f}, {r['seconds']:.0f}s", file=sys.stderr, flush=True)
    if phase == "control":
        res = controls([json.loads(l) for l in open(od / "control.jsonl")])
        for name, cell, value, ok in res: print("pass" if ok else "FAIL", "|", name, "|", cell, "|", value)
        sys.exit(0 if all(c[3] for c in res) else 3)
