"""T1821 part A: does a fitted key read text it was not fit on? Plan: results/t1821/apply/plan.md. Our own tune cipher only.

Phases: control (positive and negative controls on T1801's kept round-2 blind states), fit (the 80% fit, 3 seeds of 12
restarts), score (read the held-out 20% with the kept state, write transfer.json). Output goes under ROOT: ROOT/apply/ and
ROOT/transfer.json.

Usage: t1821_transfer.py REPO BIBLES DL GIBBS ROOT WORKERS PHASE
"""
import collections, json, math, random, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t1821_apply as T  # noqa: E402

G = T.G
SHARE, TAG, SEEDS, RESTARTS = .8, "t1821a", (1, 2, 3), 12
FLOOR, RATIO, ROTATE_BAR, SHUFFLE_BAR = .80, .8, .2, .2
STATES = [HERE.parent / "results/t1801/round2/states" / f"blind_seed{s}.txt" for s in (3, 4, 5)]


class Tune:
    """The tune cipher cut to 23,000 words, and its cut into fit and held-out words at a line end."""

    def __init__(self, repo, bib, dl, gibbs):
        G.BIN = Path(gibbs).resolve()
        self.ctx = G.Ctx(repo, bib, dl, None, None, 1)
        c = self.ctx
        lines = [json.loads(x) for x in G.TUNE.read_text().splitlines()]
        total, want, got, self.lines = len(c.tw), SHARE * len(c.tw), 0, 0
        while got < want:
            got += len(lines[self.lines])
            self.lines += 1
        self.nfit = min(got, total)
        self.units = [len(w) for w in c.tw]
        self.cut = sum(self.units[:self.nfit])
        self.fit = (c.gwords[:self.nfit], c.tw[:self.nfit], c.truth[:self.cut])
        self.held = (c.gwords[self.nfit:], c.tw[self.nfit:], c.truth[self.cut:])

    def prob(self, part):
        words, tw, truth = part
        glyphs = len({g for w in words for g in w})
        return G.problem(self.ctx, words, G.L.options, lambda u: u[0], G.glyph_count, glyphs, G.Q_TWO, tw, truth)


def rotated(state, alphabet):
    return dict(state, key=[(c + 1) % alphabet if c >= 0 else -1 for c in state["key"]])


def shuffled(state):
    used = [i for i, c in enumerate(state["key"]) if c >= 0]
    letters = [state["key"][i] for i in used]
    random.Random("1821-n3").shuffle(letters)
    key = list(state["key"])
    for i, c in zip(used, letters):
        key[i] = c
    return dict(state, key=key)


def control(t, root):
    rows, ok = [], True
    for path in STATES:
        state = T.load_state(path)
        run = T.Run(t.ctx.gwords, t.ctx.train, state)
        units, readings, seen = run.read(t.ctx.gwords)
        p1 = T.letters_of(readings) == state["letters"]
        p3 = all("".join(g for g, _ in r) == "".join(w) for r, w in zip(readings, t.ctx.gwords))
        again = run.rescore(G.BIN)["joint"]
        p2 = abs(again - state["joint"]) <= 1e-9 * abs(state["joint"])
        agree_rule = sum(run.by_rule(w) == sp for w, sp in run.fit_split.items()) / len(run.fit_split)
        n1_state = rotated(state, len(run.alphabet))
        n1 = T.Run(t.ctx.gwords, t.ctx.train, n1_state)
        rot = T.letters_of(n1.read(t.ctx.gwords)[1])
        agree = sum(a == b for a, b in zip(rot, state["letters"])) / len(state["letters"])
        rows.append(dict(state=path.name, letters=len(state["letters"]), P1_letters_byte_equal=p1, P2_rescored_joint=again,
                         P2_state_joint=state["joint"], P2_equal=p2, P3_words_rejoin=p3, words_seen=sum(seen), rule_alone_matches_fit_split=agree_rule, N1_rotated_agreement=agree,
                         N1_below_bar=agree < ROTATE_BAR))
        ok &= p1 and p2 and p3 and agree < ROTATE_BAR
    try:
        T.Run(t.ctx.gwords[:len(t.ctx.gwords) // 2], t.ctx.train, T.load_state(STATES[0]))
        n2 = False
    except ValueError as e:
        n2 = True
    ok &= n2
    res = dict(passed=ok, N2_wrong_size_state_raises=n2, bars=dict(P1="byte equal", P2="relative 1e-9", P3="equal", N1=ROTATE_BAR), rows=rows)
    (root / "apply").mkdir(parents=True, exist_ok=True)
    (root / "apply/control.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res)[:600])
    return ok


def fit(t, root, workers):
    t.ctx.workers, t.ctx.od = workers, root / "apply"
    chosen = json.loads((HERE.parent / "results/t1801/dev.json").read_text())["chosen"]
    prob = t.prob(t.fit)
    rows = []
    (root / "apply/states").mkdir(parents=True, exist_ok=True)
    for seed in SEEDS:
        runs, best = G.solve(t.ctx, prob, TAG, seed, chosen["sweeps"], chosen["t0"], restarts=RESTARTS, swaps=G.SWAPS)
        for i, r in enumerate(runs):
            rows.append(dict(seed=seed, restart=i, seed_best=i == best, joint=r["joint"], lm=r["lm"], crp=r["crp"], prior=r["prior"],
                             best_sweep=r["best_sweep"], greedy_sweeps=r["greedy_sweeps"], units_in_use=sum(c >= 0 for c in r["key"]),
                             **G.scored(prob, r)))
        (root / "apply/states" / f"fit_seed{seed}.txt").write_text(runs[best]["report"])
    kept = max(rows, key=lambda r: r["joint"])
    for r in rows:
        r["kept"] = r is kept
    (root / "apply/fit.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    (root / "apply/states/fit_kept.txt").write_text((root / "apply/states" / f"fit_seed{kept['seed']}.txt").read_text())
    print(json.dumps(kept))


def read_score(run, part):
    words, tw, truth = part
    units, readings, seen = run.read(words)
    s = T.score(run, units, tw, truth)
    out = dict(words=len(words), acc_all=s["acc_all"], acc_fit=s["acc_fit"], split_all=s["split_all"], fit_words=s["fit_words"],
               blank_words=sum(all(c == "" for _, c in r) for r in readings), share_seen=sum(seen) / len(seen))
    at, parts = 0, {True: ([], [], []), False: ([], [], [])}
    for w, u, y, was in zip(words, tw, units, seen):
        p = parts[was]
        p[0].append(y)
        p[1].append(u)
        p[2].extend(truth[at:at + len(u)])
        at += len(u)
    for was, name in ((True, "seen"), (False, "unseen")):
        us, tws, tr = parts[was]
        out[f"acc_all_{name}"] = T.score(run, us, tws, tr)["acc_all"] if us else None
        out[f"tokens_{name}"] = len(us)
    return out, "".join(c for r in readings for _, c in r)


def seed_state(root, seed):
    return T.load_state(root / "apply/states" / f"fit_seed{seed}.txt")


def score(t, root):
    ctrl = json.loads((root / "apply/control.json").read_text())
    rows = [json.loads(x) for x in (root / "apply/fit.jsonl").read_text().splitlines()]
    kept = next(r for r in rows if r["kept"])
    res = dict(fit_lines=t.lines, fit_words=t.nfit, held_words=len(t.held[0]), fit_letters=len(t.fit[2]), held_letters=len(t.held[2]),
               restarts=len(rows), kept=dict(seed=kept["seed"], restart=kept["restart"], joint=kept["joint"]), per_seed={})
    for seed in SEEDS:
        state = seed_state(root, seed)
        run = T.Run(t.fit[0], t.ctx.train, state)
        f, fit_letters = read_score(run, t.fit)
        h, held_letters = read_score(run, t.held)
        res["per_seed"][seed] = dict(joint=state["joint"], fit_letters_equal_state=fit_letters == state["letters"],
                                     fit=f, held=h, ratio=h["acc_all"] / f["acc_all"])
        if seed == kept["seed"]:
            res["kept"].update(fit=f, held=h, ratio=h["acc_all"] / f["acc_all"])
            kept_run, kept_held = run, held_letters
            (root / "apply/units.json").write_text(json.dumps(run.export()) + "\n")
            (root / "apply/heldout_letters.txt").write_text(held_letters + "\n")
    n3, _ = read_score(T.Run(t.fit[0], t.ctx.train, shuffled(kept_run.state)), t.held)
    res["N3_shuffled_key_held_acc"] = n3["acc_all"]
    side = lambda r: r >= RATIO
    ratios = {s: v["ratio"] for s, v in res["per_seed"].items()}
    k = res["kept"]
    if not ctrl["passed"] or n3["acc_all"] >= SHUFFLE_BAR or not all(v["fit_letters_equal_state"] for v in res["per_seed"].values()):
        verdict = "control-failed"
    elif k["fit"]["acc_all"] < FLOOR:
        verdict = "undecided"
    elif len({side(r) for r in [k["ratio"], *ratios.values()]}) > 1:
        verdict = "mixed"
    else:
        verdict = "supported" if side(k["ratio"]) else "refuted"
    res["bars"] = dict(fit_floor=FLOOR, held_to_fit_ratio=RATIO, N3=SHUFFLE_BAR)
    res["verdict"] = verdict
    (root / "transfer.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(dict(verdict=verdict, fit=k["fit"]["acc_all"], held=k["held"]["acc_all"], ratio=k["ratio"], n3=n3["acc_all"])))


if __name__ == "__main__":
    repo, bib, dl, gibbs, root = (Path(a).resolve() for a in sys.argv[1:6])
    workers, phase = int(sys.argv[6]), sys.argv[7]
    root.mkdir(parents=True, exist_ok=True)
    t = Tune(repo, bib, dl, gibbs)
    if phase == "control":
        sys.exit(0 if control(t, root) else 3)
    if phase == "fit":
        fit(t, root, workers)
    elif phase == "score":
        score(t, root)
