"""T1807: blind solves of the T580 tune cipher with solver_obj under current, llr and chan. Plan: results/t1807/plan.md.
No Voynich text.

Usage (env as scripts/t1807_env.sh):
  t1807_run.py REPO BIBLES WORK DL OUTDIR inputs|control|score|null"""
import hashlib, json, os, random, statistics, sys, time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mx  # noqa: E402
import objective_forecast as F  # noqa: E402
import t1800_run as W  # noqa: E402

R, S, P, O, H, L = W.R, W.S, W.P, W.O, W.H, W.L
ROOT = Path(__file__).resolve().parent.parent
TEXT, SEEDS, NAMES = "t580", (0, 1, 2), ("current", "llr", "chan")
TEMPER, MOVES, RESTARTS, WORKERS = (8, 10000, 1.5), 500_000, 128, 4
TRUE_BAR, NULL_BAR, NULLS = .90, .15, 1000
STATES = ROOT / "results/objective_forecast/states"
P1 = ("blind", "current", 0)
CONTROL = [P1] + [("true", n, 0) for n in NAMES]
SCORE = [("blind", n, s) for n in NAMES for s in SEEDS if ("blind", n, s) != P1]


def cell(kind, seed):
    """The lattice of one solve: blind lets the search choose each split, true fixes the cipher's own."""
    repo, bib, dl = H.ARGS
    mx.setup(str(repo), str(dl))
    lm = O.lm_from(R.bible_letters(bib, "Latin", "tail"))
    if kind == "blind":
        tw, truth, gwords, words, seq, tid = R.prepare(TEXT, seed)
        of, cands = L.lattice(gwords, words, seq, tid, True)
    else:
        tpages, truth = R.load(TEXT, repo)
        tw = words = [w for pg in tpages for w in pg]
        seq, tid = P.fit_stream("", tw, [True] * len(tw))
        of, cands = L.lattice(tw, tw, seq, tid, False)
    return lm, tw, truth, words, seq, tid, of, cands


def state_name(spec):
    return "{}_{}_{}.json".format(*spec)


def drop(lm):
    if hasattr(lm, "lpf"):
        os.unlink(lm.lpf)


def job(spec, od):
    kind, name, seed = spec
    t0 = time.monotonic()
    lm, tw, truth, words, seq, tid, of, cands = cell(kind, seed)
    got = W.run(S.RUST, W.body(TEXT, seed, seq, lm, W.with_tail(of, cands, None, TEMPER, name)))
    per, K, choice = W.parse(got["out"], len(cands))
    end, ids = L.final(of, cands, choice, seq, words)
    sc = P.score(end, tw, truth, {u: K[i] for u, i in tid.items()}, ids, lm)
    drop(lm)
    row = dict(text=TEXT, kind=kind, name=name, seed=seed, acc=sc["acc_all"], split_match=sc["split_all"],
               objective=got["reported"], per_letter=per, units=len(ids), types_moved=sum(c != 0 for c in choice),
               stdout_sha256=hashlib.sha256(got["out"]).hexdigest(), K=K, choice=choice)
    if kind == "blind":
        terms = F.terms(TEXT, seed, K, choice)
        rel = abs(got["reported"] - terms[name]) / abs(terms[name])
        assert rel <= 1e-6, ("reported objective differs from terms", spec, got["reported"], terms[name])
        row["terms"] = {n: terms[n] for n in NAMES}
        row["terms_rel"] = rel
    (od / "states" / state_name(spec)).write_text(json.dumps(row) + "\n")
    print(f"{kind} {name} {seed}: acc {row['acc']:.3f} split {row['split_match']:.3f} objective {row['objective']:,.2f}"
          f" cpu {got['cpu']:.0f}s wall {got['wall']:.0f}s job {time.monotonic() - t0:.0f}s", file=sys.stderr, flush=True)
    return row


def solve(specs, od):
    (od / "states").mkdir(parents=True, exist_ok=True)
    todo = [s for s in specs if not (od / "states" / state_name(s)).exists()]
    with ProcessPoolExecutor(WORKERS, initializer=H.init, initargs=(H.ARGS, MOVES, RESTARTS)) as ex:
        for fut in as_completed([ex.submit(job, s, od) for s in todo]):
            fut.result()


def read(od, spec):
    return json.loads((od / "states" / state_name(spec)).read_text())


def committed(od):
    """P0, and the truth-pinned objective of each seed under each option."""
    rows = []
    for path in sorted(STATES.glob(f"{TEXT}_*_*.json")):
        r = json.loads(path.read_text())
        t = F.terms(TEXT, r["seed"], r["K"], r["choice"])
        rows.append(dict(seed=r["seed"], kind=r["kind"], acc=r["acc"], split_match=r["split_match"],
                         rel=abs(t["current"] - r["objective"]) / abs(r["objective"]), terms={n: t[n] for n in NAMES}))
    (od / "committed.json").write_text(json.dumps(rows, indent=1) + "\n")
    return rows


def control(od):
    rows = committed(od)
    assert len(rows) == 4, len(rows)
    solve(CONTROL, od)
    got = read(od, P1)
    found = json.loads((STATES / f"{TEXT}_0_found.json").read_text())
    t844 = next(c for c in S.load(ROOT / "results/t844/final/cells.jsonl") if (c["text"], c["seed"]) == (TEXT, 0))
    true = read(od, ("true", "current", 0))
    checks = dict(
        P0=dict(largest_rel=max(r["rel"] for r in rows), passed=all(r["rel"] <= 1e-6 for r in rows)),
        P1=dict(key_same=got["K"] == found["K"], choice_same=got["choice"] == found["choice"],
                passed=got["K"] == found["K"] and got["choice"] == found["choice"]),
        P1b=dict(acc=got["acc"], t844_acc=t844["acc"], split_match=got["split_match"], t844_split_match=t844["split_match"],
                 objective_rel=abs(got["terms"]["current"] - t844["objective"]) / abs(t844["objective"])),
        P2=dict(acc=true["acc"], bar=TRUE_BAR, passed=true["acc"] >= TRUE_BAR))
    b = checks["P1b"]
    b["passed"] = b["acc"] == b["t844_acc"] and b["split_match"] == b["t844_split_match"] and b["objective_rel"] <= 1e-9
    passed = all(c["passed"] for c in checks.values())
    reported = {n: read(od, ("true", n, 0))["acc"] for n in NAMES[1:]}
    (od / "control.json").write_text(json.dumps(dict(passed=passed, checks=checks, true_splits_reported=reported), indent=1) + "\n")
    print(json.dumps(dict(passed=passed, checks=checks, true_splits_reported=reported), indent=1))
    return passed


def score(od):
    assert json.loads((od / "control.json").read_text())["passed"], "a positive control failed"
    solve(SCORE, od)


def null_job(spec, od):
    """Accuracy with the solved letters permuted among the unit ids, splits kept."""
    kind, name, seed = spec
    r = read(od, spec)
    lm, tw, truth, words, seq, tid, of, cands = cell(kind, seed)
    end, ids = L.final(of, cands, r["choice"], seq, words)
    units = list(tid)
    letters = [r["K"][tid[u]] for u in units]
    assert P.score(end, tw, truth, dict(zip(units, letters)), ids, lm)["acc_all"] == r["acc"]
    rnd = random.Random(f"t1807-null-{name}-{seed}")
    accs = []
    for _ in range(NULLS):
        rnd.shuffle(letters)
        accs.append(P.score(end, tw, truth, dict(zip(units, letters)), ids, lm)["acc_all"])
    drop(lm)
    accs.sort()
    return dict(name=name, seed=seed, acc=r["acc"], mean=statistics.fmean(accs), q99=accs[NULLS * 99 // 100],
                max=accs[-1], at_or_above=sum(a >= r["acc"] for a in accs), n=NULLS)


def null(od):
    specs = [("blind", n, s) for n in NAMES for s in SEEDS]
    with ProcessPoolExecutor(WORKERS, initializer=H.init, initargs=(H.ARGS, MOVES, RESTARTS)) as ex:
        rows = list(ex.map(null_job, specs, [od] * len(specs)))
    passed = all(r["mean"] < NULL_BAR for r in rows)
    (od / "null.json").write_text(json.dumps(dict(bar=NULL_BAR, passed=passed, rows=rows), indent=1) + "\n")
    for r in rows:
        print(f"{r['name']} {r['seed']}: acc {r['acc']:.3f} null mean {r['mean']:.3f} q99 {r['q99']:.3f} max {r['max']:.3f}")
    print("negative control passed:", passed)
    return passed


def inputs():
    """Hashes of what the solver reads for all 12 solves, the letter model's temporary path replaced."""
    S.MOVES, S.RESTARTS = MOVES, RESTARTS
    out, built = {}, {}
    for spec in CONTROL + SCORE:
        kind, name, seed = spec
        if (kind, seed) not in built:
            built[kind, seed] = cell(kind, seed)
        lm, tw, truth, words, seq, tid, of, cands = built[kind, seed]
        body = W.body(TEXT, seed, seq, lm, W.with_tail(of, cands, None, TEMPER, name))
        out[state_name(spec)] = hashlib.sha256(body.replace(lm.lpf, "LPFILE").encode()).hexdigest()
    out["lpfile"] = hashlib.sha256(Path(built["blind", 0][0].lpf).read_bytes()).hexdigest()
    for lm, *_ in built.values():
        drop(lm)
    print(json.dumps(out, sort_keys=True))


if __name__ == "__main__":
    a = sys.argv[1:]
    repo, bib, dl, od = (Path(a[i]).resolve() for i in (0, 1, 3, 4))
    H.ARGS = O.ARGS = (repo, bib, dl)
    mx.setup(str(repo), str(dl))
    od.mkdir(parents=True, exist_ok=True)
    phase = a[5]
    if phase == "inputs":
        inputs()
    elif phase == "score":
        score(od)
    else:
        sys.exit(0 if dict(control=control, null=null)[phase](od) else 3)
