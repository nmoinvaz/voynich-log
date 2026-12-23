"""T845 exact split-coordinate sweeps on project-generated ciphers only.
Usage (VOYNICH_ANNEAL, VOYNICH_ORDER=5, VOYNICH_INIT_NOISE=0.001 set):
  t845_solve.py REPO BIBLES WORK DL OUTDIR WORKERS selftest|tune|freeze|heldout|report [E8|E2]
"""
import collections, hashlib, itertools, json, math, os, random, statistics, struct, sys, tempfile, time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mx  # noqa: E402
import t618_solve as L  # noqa: E402
import t618_check as C  # noqa: E402
import t587_adapter as A  # noqa: E402

S, P, O = L.S, L.P, L.O
SEEDS = (0, 1, 2)
PERIODS = {"E8": 8192, "E2": 2048}
MOVES, RESTARTS, CAP = 1000000, 128, 512000000
CELLS = {"tune": "t580", "t535": "t535", "pliny": "pliny"}
NAMES = {"tune": "T580 B seed 900, Genesis Latin", "t535": "T535 B seed 610", "pliny": "T580 Pliny B"}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def unit_path(repo, cell):
    if cell == "pliny": return repo / "results/t814/units/t580_pliny_B.jsonl"
    return repo / f"results/t587/{CELLS[cell]}_B_units.jsonl"


def prepare(repo, cell, seed):
    tpages, truth = A.convert(A.read(unit_path(repo, cell)))
    tw = [w for pg in tpages for w in pg]
    text = "t580" if cell == "pliny" else CELLS[cell]
    gwords = P.glyph_words(tpages)
    main = L.H.seg_mdl(collections.Counter(gwords), random.Random(f"587-{text}-seg-mdl-{seed}"))
    words = [main[g] for g in gwords]
    seq, tid = P.fit_stream("", words, [True] * len(words))
    return text, tw, truth, gwords, words, seq, tid


def run_state(seq, of, cands, lm, rngseed, restarts, rate, fixed=None):
    tail = L.tail(of, cands).replace(" lattice 0.1 ", f" lattice {rate!r} ", 1)
    L.Tap.tail, L.Tap.seen = tail, []
    S.subprocess = L.Tap
    S.RESTARTS = restarts
    started = time.time()
    S.solve(seq, [-1] * len(seq), lm, random.Random(rngseed), False, None, fixed)
    seconds = time.time() - started
    (_, out), = L.Tap.seen
    lines = out.split("\n")
    stats = None
    if rate < 0:
        fields = lines[4].split()
        assert fields[0] == "exact" and len(fields) == 5
        stats = list(map(int, fields[1:]))
    return dict(K=list(map(int, lines[1].split())), choice=list(map(int, lines[3].split())),
                printed=float(lines[0]), stats=stats, seconds=seconds)


def score_state(state, of, cands, seq, words, tw, truth, tid, lm):
    end, ids = L.final(of, cands, state["choice"], seq, words)
    got = P.score(end, tw, truth, {u: state["K"][i] for u, i in tid.items()}, ids, lm)
    recomputed = L.recompute(ids, state["K"], lm)
    return dict(acc=got["acc_all"], split_match=got["split_all"], units=len(ids),
                whole_to_two=sum(len(words[t]) == 1 and len(end[t]) == 2 for t in range(len(tw))),
                score=state["printed"], score_recomputed=recomputed,
                score_difference=abs(state["printed"] - recomputed),
                objective=C.objective(of, cands, state["choice"], seq, words, state["K"], lm),
                end=end, ids=ids)


def pinned_units(tw, truth, tid, lm):
    votes, it = collections.defaultdict(collections.Counter), iter(truth)
    for w in tw:
        ys = [next(it).translate(O.NORM) for _ in w]
        if len(w) != 2:
            w, ys = [("", "".join(u[1] for u in w))], ys[:1] if len(w) == 1 else []
        for role, u, y in zip("PS" if len(w) == 2 else "W", w, ys):
            votes[role, u[1]][y] += 1
    ix = {}
    for i, c in enumerate(lm.al): ix.setdefault(c.translate(O.NORM), i)
    return {i: ix[votes[u].most_common(1)[0][0]] for u, i in tid.items() if u in votes}


def job(spec):
    cell, arm, seed = spec
    repo, bib, dl = L.H.ARGS
    mx.setup(str(repo), str(dl))
    text, tw, truth, gwords, words, seq, tid = prepare(repo, cell, seed)
    lm = O.lm_from(L.bible_letters(bib, "Latin", "tail"))
    of, cands = L.lattice(gwords, words, seq, tid, True)
    rate = -PERIODS[arm]
    rngseed = f"587-{text}-mdl-{seed}"
    blind = run_state(seq, of, cands, lm, rngseed, RESTARTS, rate)
    bs = score_state(blind, of, cands, seq, words, tw, truth, tid, lm)
    coverage = sum(any(P.strings(c[0]) == P.strings(tw[i]) for c in cands[w])
                   for i, w in enumerate(of)) / len(tw)
    fixed = pinned_units(tw, truth, tid, lm)
    pinned = run_state(seq, of, cands, lm, rngseed, 4, L.RATE, fixed)
    ps = score_state(pinned, of, cands, seq, words, tw, truth, tid, lm)
    key_proposals, candidate_evaluations, sweeps, work = blind["stats"]
    assert key_proposals == MOVES * RESTARTS and work == key_proposals + candidate_evaluations
    assert work <= CAP and max(bs["score_difference"], ps["score_difference"]) <= 1e-8
    row = dict(cell=cell, name=NAMES[cell], arm=arm, seed=seed, rate=rate, order=lm.order,
               acc=bs["acc"], split_match=bs["split_match"],
               split_start=sum(P.strings(a) == P.strings(b) for a, b in zip(words, tw)) / len(tw),
               moved=sum(P.strings(a) != P.strings(b) for a, b in zip(words, bs["end"])) / len(tw),
               candidate_coverage=coverage, choice_types=sum(len(c) > 1 for c in cands),
               choice_tokens=sum(len(cands[w]) > 1 for w in of) / len(of), keyed=len(tid),
               units_start=len(seq), units_end=len(bs["ids"]), units_true=len(truth), words=len(tw),
               whole_to_two=bs["whole_to_two"], score=bs["score"], score_recomputed=bs["score_recomputed"],
               score_difference=max(bs["score_difference"], ps["score_difference"]), objective=bs["objective"],
               pinned_acc=ps["acc"], pinned_split_match=ps["split_match"], pinned_score=ps["score"],
               pinned_objective=ps["objective"], objective_gap=bs["objective"] - ps["objective"],
               pinned_gain=ps["objective"] - bs["objective"], pinned=len(fixed),
               key_proposals=key_proposals, candidate_evaluations=candidate_evaluations,
               sweeps_per_restart=sweeps, work_units=work, budget_multiple=work / (MOVES * RESTARTS),
               seconds=blind["seconds"], pinned_seconds=pinned["seconds"], moves=MOVES, restarts=RESTARTS,
               binary_sha256=sha(S.RUST), runner_sha256=sha(__file__), units_sha256=sha(unit_path(repo, cell)),
               key_sha256=hashlib.sha256(" ".join(map(str, blind["K"])).encode()).hexdigest(),
               choice_sha256=hashlib.sha256(" ".join(map(str, blind["choice"])).encode()).hexdigest())
    os.unlink(lm.lpf)
    return row


def load_rows(path):
    return [json.loads(x) for x in Path(path).read_text().splitlines() if x.strip()] if Path(path).exists() else []


def source_hashes(repo):
    files = [p for p in (repo / "solver_t845").rglob("*") if p.is_file() and "target" not in p.parts]
    files.append(Path(__file__).resolve())
    return {str(p.relative_to(repo)): sha(p) for p in sorted(files)}


def freeze(repo, od, arm):
    assert arm in PERIODS
    rows = [r for r in load_rows(od / "runs.jsonl") if r["cell"] == "tune" and r["arm"] == arm]
    assert len(rows) == 3 and {r["seed"] for r in rows} == set(SEEDS)
    hashes = source_hashes(repo)
    binary = sha(S.RUST)
    assert all(r["binary_sha256"] == binary and r["runner_sha256"] == hashes["scripts/t845_solve.py"] for r in rows)
    result = dict(arm=arm, period=PERIODS[arm], seeds=list(SEEDS), moves=MOVES, restarts=RESTARTS,
                  cap=CAP, tune_median=statistics.median(r["acc"] for r in rows), binary_sha256=binary, files=hashes)
    (od / "freeze.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result, indent=1))


def check_frozen(repo, od, arm):
    frozen = json.loads((od / "freeze.json").read_text())
    assert frozen["arm"] == arm and frozen["binary_sha256"] == sha(S.RUST)
    assert frozen["files"] == source_hashes(repo), "frozen source or runner changed"
    return frozen


def synthetic_body(lpfile, rate):
    cands = [[[0], [1, 2]], [[1], [0]], [[2], [0]]]
    words = [0, 1, 2, 0, 1, 2]
    fields = ["solve", 1, 1.0, 4, 1, 0, 0, 2.0, .01, 0.0, 2, str(lpfile), 6, 1.0]
    fields += words + [-1] * 6 + [3, 1, 0, 1, 1, 1, 2, 0, 0.0, 0]
    fields += ["lattice", rate, 3]
    for cs in cands:
        fields.append(len(cs))
        for ids in cs: fields += [len(ids)] + ids
    fields += [len(words)] + words
    return " ".join(map(str, fields))


def synthetic_objective(choice):
    cands = [[[0], [1, 2]], [[1], [0]], [[2], [0]]]
    ids = [u for w, c in zip([0, 1, 2, 0, 1, 2], choice) for u in cands[w][c]]
    n = collections.Counter(ids)
    M = len(ids)
    return -(M - 1) + sum(v * math.log(v / M) for v in n.values())


def selftest(od):
    baseline = S.RUST + ".baseline"
    assert Path(baseline).is_file()
    with tempfile.TemporaryDirectory() as td:
        lp = Path(td) / "one.lp"
        lp.write_bytes(struct.pack("<d", -1.0))
        outputs = {}
        for name, binary, rate in (("baseline", baseline, .1), ("compatible", S.RUST, .1), ("exact", S.RUST, -1)):
            body = synthetic_body(lp, rate)
            run = S.subprocess.run([binary], input=body.encode(), capture_output=True, check=True)
            outputs[name] = run.stdout
        lines = outputs["exact"].decode().split("\n")
        choice = list(map(int, lines[3].split()))
        stats = list(map(int, lines[4].split()[1:]))
        best = max(synthetic_objective(c) for c in itertools.product(range(2), repeat=3))
        got = synthetic_objective(choice)
        controls = [
            dict(control="positive-rate stdout is byte-identical", passed=outputs["baseline"] == outputs["compatible"],
                 baseline_sha256=hashlib.sha256(outputs["baseline"]).hexdigest(),
                 new_sha256=hashlib.sha256(outputs["compatible"]).hexdigest()),
            dict(control="synthetic exact sweep reaches brute-force global optimum", passed=abs(got - best) <= 1e-12,
                 expected=best, got=got, choice=choice),
            dict(control="synthetic work cap and accounting", passed=stats == [4, 12, 2, 16],
                 got=stats, expected=[4, 12, 2, 16], budget_multiple=stats[3] / 4),
        ]
    result = dict(passed=all(c["passed"] for c in controls), controls=controls,
                  binary_sha256=sha(S.RUST), baseline_sha256=sha(baseline))
    (od / "selftest.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result, indent=1))
    return result["passed"]


def report(repo, od):
    rows = sorted(load_rows(od / "runs.jsonl"), key=lambda r: (r["cell"], r["arm"], r["seed"]))
    frozen = json.loads((od / "freeze.json").read_text())
    selected = frozen["arm"]
    med = lambda cell, arm: statistics.median(r["acc"] for r in rows if r["cell"] == cell and r["arm"] == arm)
    tune = med("tune", selected)
    held = {c: med(c, selected) for c in ("t535", "pliny")}
    verdict = "supported" if tune >= .60 and all(v >= .60 for v in held.values()) else (
        "refuted" if all(v < .30 for v in held.values()) else "undecided")
    md = ["# T845: alternating exact split sweeps and key annealing\n",
          "Issue #448. Project-generated ciphers only; no Voynich text was solved. Accuracy is T587 `acc_all`; each cell uses the median of solver seeds 0, 1, 2.\n",
          "## Verdict\n", f"**{verdict.upper()}**. The predeclared rule was applied without changing it.\n",
          "| Cell | Selected arm | Median accuracy |", "|---|---|---:|",
          f"| Tune: {NAMES['tune']} | {selected} | {tune:.3f} |"]
    md += [f"| {NAMES[c]} | {selected} | {held[c]:.3f} |" for c in ("t535", "pliny")]
    md += ["", "Supported requires all three medians >= .60. Refuted requires both held-out medians < .30; anything else is undecided.\n",
           "## Reproduction gate\n",
           "The gate passed before the search change: blind accuracies rounded to .107, .116 and .137; pinned objective gains were 869.575, 1,660.409 and 3,712.437 nats. The maximum letter-model score recomputation difference was 3.61e-11.\n",
           "## Controls and freeze\n"]
    ctl = json.loads((od / "selftest.json").read_text())
    md += ["| Control | Result |", "|---|---|"] + [f"| {c['control']} | {'pass' if c['passed'] else 'FAIL'} |" for c in ctl["controls"]]
    md += ["", f"Frozen arm: `{selected}` ({frozen['period']:,} key proposals between exact sweeps). Binary sha256: `{frozen['binary_sha256']}`. The source-file hashes are in `freeze.json`; held-out runs verified them before starting.\n",
           "## Every solve\n",
           "Found - pinned J is the blind total objective minus the post-run truth-pinned total objective. Negative values mean the pinned state is better. Candidate coverage is the share of word tokens whose true split occurs anywhere in the lattice; it was computed after the blind solve and never fed to the method.\n",
           "| Cell | Arm | Seed | Accuracy | Split start -> end | Candidate coverage | Pinned acc. | Found - pinned J | Key proposals | Split evals | Sweeps/restart | Work x baseline | Seconds |",
           "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for r in rows:
        md.append(f"| {r['cell']} | {r['arm']} | {r['seed']} | {r['acc']:.3f} | {r['split_start']:.3f} -> {r['split_match']:.3f} | "
                  f"{r['candidate_coverage']:.3f} | {r['pinned_acc']:.3f} | {r['objective_gap']:.3f} | {r['key_proposals']:,} | "
                  f"{r['candidate_evaluations']:,} | {r['sweeps_per_restart']} | {r['budget_multiple']:.3f} | {r['seconds']:.1f} |")
    tune_arms = sorted({r["arm"] for r in rows if r["cell"] == "tune"})
    md += ["", "## Tuning sequence\n",
           f"Tuning used only {NAMES['tune']}. Arms run: {', '.join(tune_arms)}. " +
           ("E2 was skipped because E8 reached .60." if tune_arms == ["E8"] and med("tune", "E8") >= .60 else
            "E2 ran because E8 did not reach .60; no further variants were added.") + "\n",
           "Each blind solve used 128 restarts x 1,000,000 key proposals. The cap was 512,000,000 work units. The separate pinned diagnostic used four restarts and the unchanged random-split mode. Raw per-seed measurements are in `runs.jsonl`.\n",
           "## Interpretation\n",
           "Exact sweeps improve conditional split choices, but they do not globally optimize the joint key-and-split state. Objective gains and reading accuracy are reported separately; candidate coverage limits what any exact sweep can recover.\n"]
    (od / "report.md").write_text("\n".join(md) + "\n")
    print(f"verdict {verdict}: tune {tune:.6f}, t535 {held['t535']:.6f}, pliny {held['pliny']:.6f}")


if __name__ == "__main__":
    repo, bib, dl = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[4]).resolve()
    od, workers, phase = Path(sys.argv[5]).resolve(), int(sys.argv[6]), sys.argv[7]
    assert 1 <= workers <= 2 and S.RUST
    od.mkdir(parents=True, exist_ok=True)
    L.H.ARGS = O.ARGS = (repo, bib, dl)
    if phase == "selftest":
        sys.exit(0 if selftest(od) else 3)
    assert os.environ.get("VOYNICH_ORDER") == "5" and os.environ.get("VOYNICH_INIT_NOISE") == "0.001"
    if phase == "report":
        report(repo, od)
        sys.exit(0)
    arm = sys.argv[8]
    if phase == "freeze":
        freeze(repo, od, arm)
        sys.exit(0)
    assert phase in ("tune", "heldout") and arm in PERIODS
    if phase == "heldout": check_frozen(repo, od, arm)
    ctl = json.loads((od / "selftest.json").read_text())
    assert ctl["passed"] and ctl["binary_sha256"] == sha(S.RUST), "selftest missing, failed, or binary changed"
    cells = ["tune"] if phase == "tune" else ["t535", "pliny"]
    path = od / "runs.jsonl"
    done = {(r["cell"], r["arm"], r["seed"]) for r in load_rows(path)}
    specs = [(cell, arm, seed) for cell in cells for seed in SEEDS if (cell, arm, seed) not in done]
    mx.setup(str(repo), str(dl))
    with ProcessPoolExecutor(workers, initializer=L.H.init, initargs=(L.H.ARGS, MOVES, RESTARTS)) as ex, path.open("a") as f:
        futs = [ex.submit(job, s) for s in specs]
        for fut in as_completed(futs):
            r = fut.result()
            f.write(json.dumps(r) + "\n")
            f.flush()
            print(f"{r['cell']} {r['arm']} seed {r['seed']}: acc {r['acc']:.6f}, split {r['split_match']:.6f}, "
                  f"coverage {r['candidate_coverage']:.6f}, gap {r['objective_gap']:.3f}, work {r['work_units']}", file=sys.stderr, flush=True)
