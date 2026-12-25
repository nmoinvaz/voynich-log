"""T844 driver for solver_t844's options; our own ciphers only, no Voynich text.

solver_t844 adds, after the lattice tail, an optional `temper R SWAP SPACING`
(parallel tempering around the unchanged T618 cold-replica anneal). With the tail
absent the binary is the baseline, byte-identical to solver/anneal.

Phases:
  control — temper R=1 output is byte-identical to no temper (the vs-solver byte
            check runs through t618_solve.py's own control, outdir control844).
  solve   — run every cell in experiments.json not yet in cells.jsonl; one row per cell.
  pinned  — post-hoc, decides nothing: per (text, seed, temper) run the same lattice
            with every unit that has a true letter pinned, for the truth-pinned objective.
  report  — results/t844/report.md from cells.jsonl, pinned.jsonl and the gate.

A cell row records the blind objective (t618_check.objective) and the T587 accuracy
and split match (truth; reported only, tuning uses the objective alone).

Usage (VOYNICH_ANNEAL -> solver_t844 binary, ORDER=5, INIT_NOISE=0.001):
  t844_run.py REPO BIBLES WORK DL OUTDIR WORKERS control|solve|pinned|report [MOVES [RESTARTS]]
"""
import collections, json, os, random, statistics, sys, time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mx  # noqa: E402
import t618_solve as L  # noqa: E402
import t618_check as C  # noqa: E402
import t844_diag as D  # noqa: E402

S, P, O, H = L.S, L.P, L.O, L.H
bible_letters = L.bible_letters


def load(text, repo):
    return D.load(text, repo)


def with_tail(of, cands, joint, temper):
    s = L.tail(of, cands)
    if joint:
        s += f" joint {joint}"
    if temper:
        r, sw, sp = temper
        s += f" temper {r} {sw} {sp}"
    return s


def solve(text, seed, seq, tid, of, cands, lm, joint, temper):
    """Returns raw stdout, key per id, choice per type, printed score, seconds."""
    L.Tap.tail, L.Tap.seen = with_tail(of, cands, joint, temper), []
    S.subprocess = L.Tap
    t0 = time.time()
    S.solve(seq, [-1] * len(seq), lm, random.Random(f"587-{text}-mdl-{seed}"), False)
    secs = time.time() - t0
    (_, out), = L.Tap.seen
    lines = out.split("\n")
    choice = [int(x) for x in lines[3].split()] or [0] * len(cands)
    return out, [int(x) for x in lines[1].split()], choice, float(lines[0]), secs


def prepare(text, seed):
    repo, bib, dl = H.ARGS
    tpages, truth = load(text, repo)
    tw = [w for pg in tpages for w in pg]
    gwords = P.glyph_words(tpages)
    main = H.seg_mdl(collections.Counter(gwords), random.Random(f"587-{text}-seg-mdl-{seed}"))
    words = [main[g] for g in gwords]
    seq, tid = P.fit_stream("", words, [True] * len(gwords))
    return tw, truth, gwords, words, seq, tid


def job(spec):
    text, seed, joint, temper = spec["text"], spec["seed"], spec.get("joint"), spec.get("temper")
    repo, bib, dl = H.ARGS
    mx.setup(str(repo), str(dl))
    tw, truth, gwords, words, seq, tid = prepare(text, seed)
    lm = O.lm_from(bible_letters(bib, "Latin", "tail"))
    of, cands = L.lattice(gwords, words, seq, tid, True)
    _, K, choice, per, secs = solve(text, seed, seq, tid, of, cands, lm, joint, temper)
    end, ids = L.final(of, cands, choice, seq, words)
    key = {u: K[i] for u, i in tid.items()}
    got = P.score(end, tw, truth, key, ids, lm)
    same = lambda ws: sum(P.strings(w) == P.strings(t) for w, t in zip(ws, tw)) / len(tw)
    row = dict(text=text, seed=seed, joint=joint, temper=temper, acc=got["acc_all"], split_match=got["split_all"],
               split_start=same(words), objective=C.objective(of, cands, choice, seq, words, K, lm),
               score=per, score_recomputed=L.recompute(ids, K, lm), seconds=secs,
               moves=S.MOVES, restarts=S.RESTARTS, order=lm.order, rate=L.RATE)
    if hasattr(lm, "lpf"):
        os.unlink(lm.lpf)
    return row


def control(od, workers):
    """temper R=1 output is byte-identical to no temper, on the t580 mdl seed 0 cell."""
    text, seed = "t580", 0
    S.RESTARTS, S.MOVES = 4, 1000000
    repo, bib, dl = H.ARGS
    mx.setup(str(repo), str(dl))
    tw, truth, gwords, words, seq, tid = prepare(text, seed)
    lm = O.lm_from(bible_letters(bib, "Latin", "tail"))
    of, cands = L.lattice(gwords, words, seq, tid, True)
    base, *_ = solve(text, seed, seq, tid, of, cands, lm, None, None)
    t1, *_ = solve(text, seed, seq, tid, of, cands, lm, None, (1, 0, 1.0))
    os.unlink(lm.lpf)
    rows = [dict(control="temper R=1 output identical to no temper, T580 mdl seed 0",
                 passed=base == t1, no_temper_bytes=len(base), temper_bytes=len(t1))]
    (od / "control.json").write_text(json.dumps(dict(controls=rows), indent=1) + "\n")
    for r in rows:
        print("pass" if r["passed"] else "FAIL", r)
    return all(r["passed"] for r in rows)


def cell_key(s):
    return (s["text"], s["seed"], s.get("joint"), tuple(s.get("temper") or ()))


def pinned_job(spec):
    """Post-hoc: the same lattice with every unit that has a true letter pinned."""
    text, seed, joint, temper = spec["text"], spec["seed"], spec.get("joint"), spec.get("temper")
    repo, bib, dl = H.ARGS
    mx.setup(str(repo), str(dl))
    tw, truth, gwords, words, seq, tid = prepare(text, seed)
    lm = O.lm_from(bible_letters(bib, "Latin", "tail"))
    of, cands = L.lattice(gwords, words, seq, tid, True)
    votes, it = collections.defaultdict(collections.Counter), iter(truth)
    for w in tw:
        ys = [next(it).translate(O.NORM) for _ in w]
        if len(w) != 2:
            w, ys = [("", "".join(u[1] for u in w))], ys[:1] if len(w) == 1 else []
        for role, u, y in zip("PS" if len(w) == 2 else "W", w, ys):
            votes[role, u[1]][y] += 1
    ix = {}
    for i, c in enumerate(lm.al):
        ix.setdefault(c.translate(O.NORM), i)
    fixed = {i: ix[votes[u].most_common(1)[0][0]] for u, i in tid.items() if u in votes}
    L.Tap.tail, L.Tap.seen = with_tail(of, cands, joint, temper), []
    S.subprocess = L.Tap
    S.solve(seq, [-1] * len(seq), lm, random.Random(f"587-{text}-mdl-{seed}"), False, None, fixed)
    lines = L.Tap.seen[0][1].split("\n")
    K = [int(x) for x in lines[1].split()]
    choice = [int(x) for x in lines[3].split()] or [0] * len(cands)
    end, ids = L.final(of, cands, choice, seq, words)
    got = P.score(end, tw, truth, {u: K[i] for u, i in tid.items()}, ids, lm)
    os.unlink(lm.lpf)
    return dict(text=text, seed=seed, joint=joint, temper=temper, pinned=len(fixed), pinned_acc=got["acc_all"],
                pinned_objective=C.objective(of, cands, choice, seq, words, K, lm))


def solve_phase(od, workers, phase):
    specs = json.loads((od / "experiments.json").read_text())
    path = od / ("cells.jsonl" if phase == "solve" else "pinned.jsonl")
    done = {cell_key(r) for r in S.load(path)}
    todo = [s for s in specs if cell_key(s) not in done]
    if not todo:
        print("nothing to do")
        return
    fn = job if phase == "solve" else pinned_job
    with ProcessPoolExecutor(workers, initializer=H.init, initargs=(H.ARGS, S.MOVES, S.RESTARTS)) as ex, open(path, "a") as f:
        futs = [ex.submit(fn, s) for s in todo]
        for fut in as_completed(futs):
            r = fut.result()
            f.write(json.dumps(r) + "\n")
            f.flush()
            if phase == "pinned":
                print(f"{r['text']} seed {r['seed']} temp {r['temper']}: pinned_acc {r['pinned_acc']:.3f} pinned_obj {r['pinned_objective']:,.0f}", file=sys.stderr, flush=True)
            else:
                print(f"{r['text']} seed {r['seed']} joint {r['joint']} temp {r['temper']}: acc {r['acc']:.3f} split {r['split_match']:.3f} obj {r['objective']:,.0f} {r['seconds']:.0f}s", file=sys.stderr, flush=True)


def cfg(label):
    return label if label else "(none)"


def report(od):
    rows = S.load(od / "cells.jsonl")
    keyed = [dict(r, _k=cell_key(r)) for r in rows]
    keys = {r["_k"] for r in keyed}
    med = {k: statistics.median(r["acc"] for r in keyed if r["_k"] == k) for k in keys}
    lines = ["# T844: a better stochastic search against the split/key barrier\n",
             "Plan: plan.md; reproduction gate: gate.md. Our own ciphers only; no Voynich text.\n",
             f"`{rows[0]['restarts']}` restarts x `{rows[0]['moves']:,}` moves, order `{rows[0]['order']}`, split-move share `{rows[0]['rate']}`.\n",
             "## Median by cell\n", "| Text | Joint | Temper (R, swap, spacing) | Accuracy |", "|---|---|---|---:|"]
    for k in sorted(keys):
        lines.append(f"| {k[0]} | {cfg(k[2])} | {cfg(k[3])} | {med[k]:.3f} |")
    lines += ["\n## Every cell\n", "| Text | Seed | Joint | Temper | Accuracy | Split match | Objective | Score | Seconds |",
              "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for r in sorted(keyed, key=lambda r: (r["text"], r["seed"], repr(r["temper"]))):
        lines.append(f"| {r['text']} | {r['seed']} | {cfg(r['joint'])} | {cfg(r['temper'])} | {r['acc']:.3f} | {r['split_match']:.3f} | {r['objective']:,.0f} | {r['score']:.4f} | {r['seconds']:.0f} |")
    worst = max(abs(r["score"] - r["score_recomputed"]) for r in rows)
    lines.append(f"\nScore recomputed from the key and splits of all {len(rows)} solves: largest difference {worst:.1e}.\n")
    if (od / "pinned.jsonl").exists():
        pin = {cell_key(r): r for r in S.load(od / "pinned.jsonl")}
        lines += ["## Found minus truth-pinned (post-hoc, decides nothing)\n",
                  "| Text | Seed | Joint | Temper | Found objective | Truth-pinned objective | Gap (nats) | Pinned accuracy |",
                  "|---|---|---|---|---:|---:|---:|---:|"]
        for r in sorted(keyed, key=lambda r: (r["text"], r["seed"], repr(r["temper"]))):
            p = pin[cell_key(r)]
            lines.append(f"| {r['text']} | {r['seed']} | {cfg(r['joint'])} | {cfg(r['temper'])} | {r['objective']:,.0f} | {p['pinned_objective']:,.0f} | {r['objective'] - p['pinned_objective']:,.0f} | {p['pinned_acc']:.3f} |")
    (od / "report.md").write_text("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    argv = sys.argv[1:]
    repo = Path(argv[0]).resolve()
    bib = Path(argv[1]).resolve()
    dl = Path(argv[3]).resolve()
    od = Path(argv[4]).resolve()
    workers = int(argv[5])
    phase = argv[6]
    S.MOVES = int(argv[7]) if len(argv) > 7 else 1000000
    S.RESTARTS = int(argv[8]) if len(argv) > 8 else 128
    H.ARGS = (repo, bib, dl)
    O.ARGS = H.ARGS
    od.mkdir(parents=True, exist_ok=True)
    mx.setup(str(repo), str(dl))
    if phase == "control":
        sys.exit(0 if control(od, workers) else 3)
    if phase in ("solve", "pinned"):
        solve_phase(od, workers, phase)
        sys.exit(0)
    if phase == "report":
        report(od)
        sys.exit(0)
    raise SystemExit("unknown phase")