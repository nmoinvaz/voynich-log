"""T845 reproduction gate: T618's blind lattice and truth-pinned diagnostic on T580 B.
Usage (VOYNICH_ANNEAL, VOYNICH_ORDER=5, VOYNICH_INIT_NOISE=0.001 set):
  t845_repro.py REPO BIBLES WORK DL OUTDIR WORKERS gate
"""
import collections, hashlib, json, os, random, statistics, sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mx  # noqa: E402
import t618_solve as L  # noqa: E402
import t618_check as C  # noqa: E402

S, P, O = L.S, L.P, L.O
EXPECTED_ACC = (.107, .116, .137)
EXPECTED_GAP = (869.5752449229, 1660.4089834037, 3712.4370567563)


def job(seed):
    repo, bib, dl = L.H.ARGS
    mx.setup(str(repo), str(dl))
    tw, truth, gwords, words, flags, seq, tid = L.prepare("t580", "L", seed)
    lm = O.lm_from(L.bible_letters(bib, "Latin", "tail"))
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
    pinned = {i: ix[votes[u].most_common(1)[0][0]] for u, i in tid.items() if u in votes}
    rows = []
    for name, restarts, fixed in (("blind", 128, None), ("pinned", 4, pinned)):
        S.RESTARTS = restarts
        L.Tap.tail, L.Tap.seen = L.tail(of, cands), []
        S.subprocess = L.Tap
        S.solve(seq, [-1] * len(seq), lm, random.Random(f"587-t580-mdl-{seed}"), False, None, fixed)
        lines = L.Tap.seen[0][1].split("\n")
        K = [int(x) for x in lines[1].split()]
        choice = [int(x) for x in lines[3].split()]
        end, ids = L.final(of, cands, choice, seq, words)
        got = P.score(end, tw, truth, {u: K[i] for u, i in tid.items()}, ids, lm)
        printed = float(lines[0])
        recomputed = L.recompute(ids, K, lm)
        rows.append(dict(seed=seed, state=name, restarts=restarts, pinned=len(fixed or {}), keyed=len(tid),
                         acc=got["acc_all"], split_match=got["split_all"], units=len(ids),
                         whole_to_two=sum(len(words[t]) == 1 and len(end[t]) == 2 for t in range(len(tw))),
                         words=len(tw), score=printed, score_recomputed=recomputed,
                         score_difference=abs(printed - recomputed),
                         objective=C.objective(of, cands, choice, seq, words, K, lm),
                         moves=S.MOVES, order=lm.order))
    os.unlink(lm.lpf)
    return rows


def gate(od, rows):
    blind = {r["seed"]: r for r in rows if r["state"] == "blind"}
    pinned = {r["seed"]: r for r in rows if r["state"] == "pinned"}
    gaps = [pinned[s]["objective"] - blind[s]["objective"] for s in L.SEEDS]
    checks = [
        dict(control="blind accuracies reproduce T618", expected=EXPECTED_ACC,
             got=[blind[s]["acc"] for s in L.SEEDS],
             passed=all(round(blind[s]["acc"], 3) == a for s, a in zip(L.SEEDS, EXPECTED_ACC))),
        dict(control="blind median", expected=.116, got=statistics.median(r["acc"] for r in blind.values()),
             passed=round(statistics.median(r["acc"] for r in blind.values()), 3) == .116),
        dict(control="truth-pinned objective gaps", expected=EXPECTED_GAP, got=gaps,
             passed=all(g > 0 and abs(g - e) <= 2 for g, e in zip(gaps, EXPECTED_GAP))),
        dict(control="letter-model score recomputation", got=max(r["score_difference"] for r in rows),
             passed=all(r["score_difference"] <= 1e-8 for r in rows)),
    ]
    result = dict(passed=all(c["passed"] for c in checks), moves=1000000, blind_restarts=128,
                  pinned_restarts=4, binary_sha256=hashlib.sha256(Path(S.RUST).read_bytes()).hexdigest(), checks=checks)
    (od / "gate.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result, indent=1), flush=True)
    return result["passed"]


if __name__ == "__main__":
    repo, bib, dl = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[4]).resolve()
    od, workers, phase = Path(sys.argv[5]).resolve(), int(sys.argv[6]), sys.argv[7]
    assert phase == "gate" and workers <= 2
    assert S.RUST and os.environ.get("VOYNICH_ORDER") == "5" and os.environ.get("VOYNICH_INIT_NOISE") == "0.001"
    od.mkdir(parents=True, exist_ok=True)
    L.H.ARGS = O.ARGS = (repo, bib, dl)
    mx.setup(str(repo), str(dl))
    rows = []
    with ProcessPoolExecutor(workers, initializer=L.H.init, initargs=(L.H.ARGS, 1000000, 128)) as ex:
        futs = [ex.submit(job, seed) for seed in L.SEEDS]
        for fut in as_completed(futs):
            got = fut.result()
            rows.extend(got)
            print(f"seed {got[0]['seed']}: blind {got[0]['acc']:.6f}, pinned {got[1]['acc']:.6f}, "
                  f"gap {got[1]['objective'] - got[0]['objective']:.6f}", file=sys.stderr, flush=True)
    rows.sort(key=lambda r: (r["seed"], r["state"]))
    with (od / "reproduction.jsonl").open("w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    sys.exit(0 if gate(od, rows) else 3)
