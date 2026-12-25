"""T1810 driver: gibbs_t1801 on the T580 tune cipher and two decoys. Plan: results/t1810/plan.md.

Phases: problems (digest of every problem file), controls, rates (the clean and noisy restarts and R), rest (gate,
decoys, small and domain restarts), report (rows, best states and summary from the cached reports).

Usage: t1810_run.py REPO BIBLES WORK DL OUTDIR WORKERS PHASE
WORK holds one report per restart; a report already there is not solved again.
"""
import array, hashlib, json, math, random, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
RES = HERE.parent / "results"
sys.path.insert(0, str(HERE))
import t1801_run as R  # noqa: E402
import t1806_bench as BN  # noqa: E402
import t1806_score as SC  # noqa: E402
import t1808_lm as DM  # noqa: E402

L, H = R.L, R.H
T0, SWEEPS = 5, 1000
# arm: (solver seeds, restarts per seed)
ARMS = dict(clean=(4, 12), noisy=(4, 12), shuffle=(3, 8), timm=(3, 8), small=(3, 8), domain=(3, 8))
RATE_ARMS = ("clean", "noisy")
GATES = dict(gate_clean="clean", gate_noisy="noisy")
SUCCESS, CAP = .5, 96
TUNE = R.TUNE
TIMM = "timm_gen/repo/executable/generate/generated_text.txt"


def seed_of(arm, seed, restart):
    return int.from_bytes(hashlib.sha256(f"1810-{arm}-{seed}-{restart}".encode()).digest()[:8], "big")


def records():
    return BN.cut([json.loads(x) for x in TUNE.read_text().splitlines()])


def strings(recs):
    return [["".join(u[1] for u in w) for w in ln] for ln in recs]


def shuffled(recs):
    """Within each line, permute the units of one role among that role's slots."""
    rnd, out = random.Random("1810-shuffle"), []
    for ln in recs:
        new = [[None] * len(w) for w in ln]
        for role in "PSU":
            slots = [(i, j) for i, w in enumerate(ln) for j, u in enumerate(w) if u[0] == role]
            units = [ln[i][j] for i, j in slots]
            rnd.shuffle(units)
            for (i, j), u in zip(slots, units):
                new[i][j] = u
        assert all(u is not None for w in new for u in w), "a unit has a role other than P, S or U"
        out.append(new)
    return out


class Arm:
    """One cipher and letter model: its lines of written words, its problem and its truth (None for Timm)."""
    def __init__(self, ctx, lines, truth, train=None):
        self.lines, self.truth = lines, truth
        gwords = [tuple(H.G.findall(w)) for ln in lines for w in ln]
        assert ["".join(g) for g in gwords] == [w for ln in lines for w in ln]
        glyphs = len({g for w in gwords for g in w})
        self.prob = R.problem(ctx, gwords, L.options, lambda u: u[0], R.glyph_count, glyphs, R.Q_TWO, [], [])
        if train is not None:
            self.prob.update(train=train, alphabet="".join(sorted(set(train))))
        self.words = len(gwords)

    def body(self, seed):
        return R.text(self.prob, SWEEPS, T0, R.HOLD, R.GREEDY, seed, swaps=R.SWAPS)

    def guess(self, choice, key):
        """The state's reading as T1806 guess lines."""
        p, it, out = self.prob, iter(self.prob["words"]), []
        for ln in self.lines:
            units = []
            for _ in ln:
                t = next(it)
                units += [[p["labels"][u][1], p["alphabet"][key[u]]] for u in p["types"][t][choice[t]]]
            out.append(units)
        return out


class Arms:
    def __init__(self, ctx, dl):
        self.ctx, self.dl, self.made = ctx, dl, {}
        self.recs = records()
        self.rates = json.loads((RES / "t1806" / "noise.json").read_text())["rates"]

    def __getitem__(self, name):
        name = GATES.get(name, name)
        if name not in self.made:
            self.made[name] = self.make(name)
        return self.made[name]

    def make(self, name):
        ctx, recs = self.ctx, self.recs
        if name == "clean":
            arm = Arm(ctx, strings(recs), truth_of(recs))
            assert arm.words == len(ctx.gwords)
            blind = R.blind_problem(ctx)
            assert all(arm.prob[k] == blind[k] for k in ("alphabet", "train", "units", "labels", "types", "words", "glyphs", "q"))
            return arm
        if name == "noisy":
            lines, moves = BN.noisy(strings(recs), "t580tune", self.rates)
            arm = Arm(ctx, lines, truth_of(recs))
            arm.moves = dict(moves)
            return arm
        if name == "shuffle":
            mixed = shuffled(recs)
            return Arm(ctx, strings(mixed), truth_of(mixed))
        if name == "timm":
            text = (self.dl / TIMM).read_text().splitlines()
            return Arm(ctx, [ln.split() for ln in text if not ln.startswith("#") and ln.split()], None)
        if name == "small":
            cut = BN.cut(recs, self["timm"].words)
            return Arm(ctx, strings(cut), truth_of(cut))
        assert name == "domain"
        return Arm(ctx, strings(recs), truth_of(recs), DM.domain_letters(self.dl, False))


def truth_of(recs):
    return [[[[u[1], u[2]] for u in w] for w in ln] for ln in recs]


def parse(report):
    rows = dict(line.split(" ", 1) for line in report.splitlines())
    lm, crp, prior = map(float, rows["parts"].split())
    best, greedy = map(int, rows["sweeps"].split())
    return dict(joint=float(rows["joint"]), lm=lm, crp=crp, prior=prior, best_sweep=best, greedy_sweeps=greedy,
                choice=[int(x) for x in rows["choice"].split()], key=[int(x) for x in rows["key"].split()], letters=rows["letters"])


def scored(arm, choice, key, letters=None):
    guess = arm.guess(choice, key)
    if letters is not None:
        assert "".join(u[1] for ln in guess for u in ln) == letters, "the scored guess differs from the binary's letters"
    if arm.truth is None:
        return dict(acc=None, split=None)
    got = SC.score(arm.truth, guess)
    return dict(acc=got["acc"], split=got["split"])


def problems(arms):
    out = {}
    for name in ARMS:
        arm = arms[name]
        out[name] = dict(sha256=hashlib.sha256(arm.body(0).encode()).hexdigest(), words=arm.words, unit_types=len(arm.prob["units"]),
                         word_types=len(arm.prob["types"]), glyphs=arm.prob["glyphs"], alphabet=arm.prob["alphabet"],
                         train_letters=len(arm.prob["train"]))
    out["noisy"]["moves"] = arms["noisy"].moves
    return out


def controls(arms, od):
    ctx, rows = arms.ctx, []

    def row(name, value, bar, passed):
        rows.append(dict(control=name, value=value, bar=bar, passed=bool(passed)))
        print(json.dumps(rows[-1]), flush=True)

    clean, noisy = arms["clean"], arms["noisy"]
    got = R.binary("solve", clean.body(R.restart_seed("blind", 5, 0)))
    stored = RES / "t1801" / "round2" / "states" / "blind_seed5.txt"
    kept = json.loads((RES / "t1801" / "round2" / "blind.json").read_text())["kept"]
    mine = scored(clean, got["choice"], got["key"], got["letters"])
    same = got["report"].encode() == stored.read_bytes()
    row("P1 replay", dict(state_identical=same, **mine), dict(state_identical=True, acc=kept["acc"], split=kept["split_match"]),
        same and abs(mine["acc"] - kept["acc"]) <= 1e-12 and abs(mine["split"] - kept["split_match"]) <= 1e-12)

    text = DM.domain_letters(arms.dl, False)
    lm = DM.model(text, 3)
    meta = json.dumps(dict(order=3, al="".join(lm.al), freq=lm.freq, pf=lm.pf, letters=len(text))) + "\n"
    want = dict(line.split("  ")[::-1] for line in (RES / "t1808" / "models.sha256").read_text().splitlines())
    have = {"domain_literal_o3.json": hashlib.sha256(meta.encode()).hexdigest(),
            "domain_literal_o3.lp": hashlib.sha256(array.array("d", lm.lp).tobytes()).hexdigest()}
    row("P2 domain model", have, {k: want[k] for k in have}, all(want[k] == v for k, v in have.items()))

    guess = [[u for w in ln for u in w] for ln in clean.truth]
    for ln, units in zip(noisy.lines, guess):
        assert "".join(ln) == "".join(u[0] for u in units), "the noisy copy moved a glyph"
    true = SC.score(noisy.truth, guess)
    row("P3 truth on noisy", dict(acc=true["acc"], split=true["split"]), 1.0, true["acc"] == 1.0 and true["split"] == 1.0)

    key = list(got["key"])
    used = [u for u, c in enumerate(key) if c >= 0]
    letters = [key[u] for u in used]
    random.Random("1810-n1").shuffle(letters)
    for u, c in zip(used, letters):
        key[u] = c
    null = scored(clean, got["choice"], key)
    row("N1 permuted key", null, "acc < .15", null["acc"] < .15)

    res = dict(passed=all(r["passed"] for r in rows), rows=rows)
    (od / "controls.json").write_text(json.dumps(res, indent=1) + "\n")
    print("controls:", "passed" if res["passed"] else "FAILED")
    return res["passed"]


def report_path(work, arm, seed, restart):
    return work / "reports" / arm / f"{seed}-{restart:02d}.txt"


def solve(arms, work, workers, jobs):
    """jobs: (arm, seed, restart). One binary run each, unless its report is already in WORK."""
    todo = [j for j in jobs if not report_path(work, *j).exists()]
    for name in sorted({j[0] for j in todo}):
        arms[name]
    print(f"{len(todo)} restarts to solve, {len(jobs) - len(todo)} already there", file=sys.stderr, flush=True)

    def one(job):
        t = time.time()
        got = R.binary("solve", arms[job[0]].body(seed_of(*job)))
        path = report_path(work, *job)
        path.parent.mkdir(parents=True, exist_ok=True)
        part = path.with_suffix(".part")
        part.write_text(got["report"])
        part.rename(path)
        print(f"  {job[0]} seed {job[1]} restart {job[2]}: joint {got['joint']:.1f} {time.time() - t:.0f}s", file=sys.stderr, flush=True)

    with ThreadPoolExecutor(workers) as ex:
        list(ex.map(one, todo))


def arm_jobs(name):
    seeds, restarts = ARMS[name]
    return [(name, s, r) for s in range(seeds) for r in range(restarts)]


def row_of(arms, work, job):
    report = report_path(work, *job).read_bytes()
    got = parse(report.decode())
    arm = arms[job[0]]
    s = scored(arm, got["choice"], got["key"], got["letters"])
    n = len(got["letters"])
    return dict(arm=job[0], seed=job[1], restart=job[2], joint=got["joint"], lm=got["lm"], crp=got["crp"], prior=got["prior"],
                units=n, joint_per_unit=got["joint"] / n, joint_per_word=got["joint"] / arm.words, lm_per_unit=got["lm"] / n,
                acc=s["acc"], split=s["split"], success=None if s["acc"] is None else s["acc"] >= SUCCESS,
                units_in_use=sum(c >= 0 for c in got["key"]), best_sweep=got["best_sweep"], greedy_sweeps=got["greedy_sweeps"],
                state_sha256=hashlib.sha256(report).hexdigest())


def tail_at_least(k, n, p):
    return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1))


def interval(k, n):
    """Clopper-Pearson 95%, by bisection."""
    def root(f):
        lo, hi = 0.0, 1.0
        for _ in range(60):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if f(mid) else (lo, mid)
        return (lo + hi) / 2
    low = 0.0 if k == 0 else root(lambda p: tail_at_least(k, n, p) < .025)
    high = 1.0 if k == n else root(lambda p: tail_at_least(k + 1, n, p) < .975)
    return [low, high]


def needed(p):
    """The smallest R with 1 - (1 - p)^R >= .95; None when p is 0."""
    if p <= 0:
        return None
    r = 1
    while 1 - (1 - p) ** r < .95:
        r += 1
    return r


def rates(arms, work):
    out = {}
    for name in RATE_ARMS:
        rows = [row_of(arms, work, j) for j in arm_jobs(name)]
        k, n = sum(r["success"] for r in rows), len(rows)
        out[name] = dict(k=k, n=n, p=k / n, interval=interval(k, n))
    nonzero = [v["p"] for v in out.values() if v["k"]]
    r = needed(min(nonzero)) if nonzero else None
    lows = [v["interval"][0] for v in out.values() if v["k"]]
    return dict(arms=out, p_low=min(nonzero) if nonzero else None, needed=r, run=None if r is None else min(r, CAP),
                needed_at_lower_end=needed(min(lows)) if lows else None)


def gate_jobs(rate):
    return [] if rate["run"] is None else [(g, 0, r) for g in GATES for r in range(rate["run"])]


def report(arms, work, od):
    rate = rates(arms, work)
    jobs = [j for name in ARMS for j in arm_jobs(name)] + gate_jobs(rate)
    rows = [row_of(arms, work, j) for j in jobs]
    (od / "runs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    by = {name: [r for r in rows if r["arm"] == name] for name in [*ARMS, *GATES]}
    (od / "states").mkdir(exist_ok=True)
    summary = dict(rate=rate, arms={}, gate={})
    for name, got in by.items():
        if not got:
            continue
        best = max(got, key=lambda r: r["joint"])
        (od / "states" / f"{name}.txt").write_bytes(report_path(work, name, best["seed"], best["restart"]).read_bytes())
        a = dict(n=len(got), best_joint=best, best_joint_per_unit=max(r["joint_per_unit"] for r in got),
                 best_joint_per_word=max(r["joint_per_word"] for r in got),
                 best_lm_per_unit=max(r["lm_per_unit"] for r in got), units=[min(r["units"] for r in got), max(r["units"] for r in got)])
        if best["acc"] is not None:
            k = sum(r["success"] for r in got)
            seeds = sorted({r["seed"] for r in got})
            a.update(successes=k, p=k / len(got), interval=interval(k, len(got)), at_85=sum(r["acc"] >= .85 for r in got),
                     per_seed=[dict(seed=s, successes=sum(r["success"] for r in got if r["seed"] == s),
                                    best_joint_acc=max((r for r in got if r["seed"] == s), key=lambda r: r["joint"])["acc"],
                                    max_acc=max(r["acc"] for r in got if r["seed"] == s)) for s in seeds])
        summary["arms"][name] = a
    for gate, name in GATES.items():
        if by[gate]:
            best = summary["arms"][gate]["best_joint"]
            summary["gate"][name] = dict(restarts=len(by[gate]), restart=best["restart"], acc=best["acc"], split=best["split"],
                                         passed=best["acc"] >= SUCCESS and rate["arms"][name]["k"] > 0)
        else:
            summary["gate"][name] = dict(restarts=0, passed=False)
    won = [r for name in RATE_ARMS for r in by[name] if r["success"]]
    lost = [r for name in RATE_ARMS for r in by[name] if not r["success"]]
    decoy = summary["arms"]["shuffle"]["best_joint_per_unit"]
    summary["competitor"] = dict(
        lowest_success_per_unit=min((r["joint_per_unit"] for r in won), default=None),
        highest_failure_per_unit=max((r["joint_per_unit"] for r in lost), default=None),
        margin_needed=min(r["joint_per_unit"] for r in won) - decoy if won else None,
        clean_over_shuffle=summary["arms"]["clean"]["best_joint_per_unit"] - decoy,
        small_over_timm=summary["arms"]["small"]["best_joint_per_unit"] - summary["arms"]["timm"]["best_joint_per_unit"])
    summary["weakest_p"] = None if rate["run"] is None else 1 - .05 ** (1 / rate["run"])
    (od / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps(dict(rate=rate, gate=summary["gate"], competitor=summary["competitor"], weakest_p=summary["weakest_p"]), indent=1))


def main():
    repo, bib, work, dl, od = (Path(a).resolve() for a in sys.argv[1:6])
    workers, phase = int(sys.argv[6]), sys.argv[7]
    od.mkdir(parents=True, exist_ok=True)
    ctx = R.Ctx(repo, bib, dl, work, od, workers)
    arms = Arms(ctx, dl)
    if phase == "problems":
        print(json.dumps(problems(arms), indent=1))
        return 0
    if phase == "controls":
        return 0 if controls(arms, od) else 3
    assert json.loads((od / "controls.json").read_text())["passed"], "the controls have not passed"
    if phase == "rates":
        both = [j for pair in zip(*(arm_jobs(n) for n in RATE_ARMS)) for j in pair]
        solve(arms, work, workers, both)
        rate = rates(arms, work)
        (od / "rates.json").write_text(json.dumps(rate, indent=1) + "\n")
        print(json.dumps(rate, indent=1))
        return 0
    if phase == "rest":
        rate = rates(arms, work)
        solve(arms, work, workers, gate_jobs(rate) + [j for name in ARMS if name not in RATE_ARMS for j in arm_jobs(name)])
        return 0
    assert phase == "report"
    report(arms, work, od)
    return 0


if __name__ == "__main__":
    sys.exit(main())
