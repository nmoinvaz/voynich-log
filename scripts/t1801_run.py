"""T1801 driver for gibbs_t1801: our own ciphers only, no held-out cipher, no Voynich text. Plan: results/t1801/plan.md.

Phases: build (digest of the problem files), check1pre (random starts and a blind state), dev (schedule
choice), check2, check3, check1 (every state). Each check writes its rows and states under OUTDIR.
Round 2 (results/t1801/round2.md): r2check2, r2check3, r2blind.

Usage: t1801_run.py REPO BIBLES WORK DL OUTDIR WORKERS PHASE
"""
import collections, hashlib, json, random, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import mx  # noqa: E402
import t618_solve as L  # noqa: E402
import t587_adapter as A  # noqa: E402
import t227_228 as B  # noqa: E402
import t231_naibbe_hybrid as N  # noqa: E402
import t1801_score as Q  # noqa: E402

P, H, O = L.P, L.H, L.O
BIN = HERE.parent / "gibbs_t1801" / "target" / "release" / "gibbs_t1801"
TUNE = HERE.parent / "results" / "t587" / "t580_B_units.jsonl"
ALPHA, P_END, Q_TWO = 1.0, .5, .5
ROLE = {"U": 0, "W": 0, "B": 0, "P": 1, "S": 2}
RESTARTS, HOLD, GREEDY = 4, 200, 50
GRID = [(t0, sweeps) for sweeps in (1000, 3000) for t0 in (5, 20)]  # cheapest first
NEAR = 10.0  # nats within which a cheaper cell wins
BARS = {"check2": .95, "check3": .90}
BLIND_SWEEPS, BLIND_T0 = 100, 10
SEEDS2, SWAPS = (3, 4, 5), 10


class Ctx:
    def __init__(self, repo, bib, dl, work, od, workers):
        self.bib, self.work, self.od, self.workers = bib, work, od, workers
        mx.setup(str(repo), str(dl))
        self.train = L.bible_letters(bib, "Latin", "tail")
        self.alphabet = "".join(sorted(set(self.train)))
        tpages, self.truth = A.convert(A.read(TUNE))
        self.tw = [w for pg in tpages for w in pg]
        self.gwords = P.glyph_words(tpages)


def problem(ctx, words, options, role, length, glyphs, q, tw, truth):
    """words: a word type per written word; options: per type, the splits it may take, each a tuple of unit labels.
    role and length map a label to its cache role and glyph count. tw and truth are the true words and letters."""
    ids, types, tid = {}, [], {}
    for w in words:
        if w not in tid:
            tid[w] = len(types)
            types.append([[ids.setdefault(u, len(ids)) for u in split] for split in options(w)])
    units = [(ROLE[role(u)], length(u)) for u in ids]
    return dict(alphabet=ctx.alphabet, train=ctx.train, alpha=ALPHA, p_end=P_END, glyphs=glyphs, q=q, units=units,
                labels=list(ids), types=types, words=[tid[w] for w in words], tw=tw, truth=truth)


def glyph_count(u):
    return len(H.G.findall(u[1]))


def true_problem(ctx):
    glyphs = len({g for w in ctx.gwords for g in w})
    return problem(ctx, ctx.tw, lambda w: [w], lambda u: u[0], glyph_count, glyphs, None, ctx.tw, ctx.truth)


def blind_problem(ctx):
    glyphs = len({g for w in ctx.gwords for g in w})
    return problem(ctx, ctx.gwords, L.options, lambda u: u[0], glyph_count, glyphs, Q_TWO, ctx.tw, ctx.truth)


def sub_problem(ctx):
    plain = "".join(ctx.truth)
    letters = sorted(set(plain))
    symbols = [f"x{i:02d}" for i in range(len(letters))]
    random.Random("1801-sub").shuffle(symbols)
    code = dict(zip(letters, symbols))
    tw = [(("W", code[c]),) for c in plain]
    return problem(ctx, tw, lambda w: [w], lambda u: u[0], lambda u: 1, len(letters), None, tw, list(plain))


def dev_problem(ctx):
    rnd = random.Random("1801-dev")
    words = [w for w in (N.clean(w) for w in B.bible_u(ctx.bib, "Latin")) if w]
    held = words[20000:30000]
    plain = "".join(held)[:len(ctx.truth)]
    assert len(plain) == len(ctx.truth), "the development segment is too short"
    tune = "".join(ctx.truth).translate(O.NORM)
    assert len("".join(words[:20000])) > 2 * len(tune) and plain[:100].translate(O.NORM) not in tune, "development text overlaps the tune cipher's"
    tables = {}
    for role, h in (("U", 8), ("P", 4), ("S", 9)):
        seen = set()
        for c in sorted(set(plain)):
            tables[role, c] = []
            while len(tables[role, c]) < h:
                g = tuple(rnd.randrange(20) for _ in range(rnd.randint(1, 4)))
                if g not in seen:
                    seen.add(g)
                    tables[role, c].append(g)
    tw, at = [], 0
    while at < len(plain):
        roles = "U" if rnd.random() < .5 or at + 1 == len(plain) else "PS"
        word = []
        for role in roles:
            g, = rnd.choices(tables[role, plain[at]], weights=[1 / k for k in range(1, len(tables[role, plain[at]]) + 1)])
            word.append((role, ".".join(map(str, g))))
            at += 1
        tw.append(tuple(word))
    length = lambda u: u[1].count(".") + 1
    glyphs = len({g for w in tw for u in w for g in u[1].split(".")})
    return problem(ctx, tw, lambda w: [w], lambda u: u[0], length, glyphs, None, tw, list(plain))


BUILD = dict(sub=sub_problem, true=true_problem, blind=blind_problem, dev=dev_problem)


def text(prob, sweeps, t0, hold, greedy, seed, state=None, swaps=0):
    out = ["A", prob["alphabet"], "T", prob["train"], "P", repr(prob["alpha"]), repr(prob["p_end"]), str(prob["glyphs"]),
           repr(-1.0 if prob["q"] is None else prob["q"]), "U", str(len(prob["units"]))]
    out += [f"{r} {n}" for r, n in prob["units"]]
    out += ["Y", str(len(prob["types"]))]
    out += [f"{len(c)} " + " ".join(f"{len(s)} " + " ".join(map(str, s)) for s in c) for c in prob["types"]]
    out += ["W", str(len(prob["words"])), " ".join(map(str, prob["words"]))]
    out += ["S", str(sweeps), repr(float(t0)), str(hold), str(greedy), str(seed)]
    out += ["X", str(swaps)] if swaps else []
    out += ["I", "0"] if state is None else ["I", "1", " ".join(map(str, state["choice"])), " ".join(map(str, state["key"]))]
    return "\n".join(out) + "\n"


def binary(mode, body):
    r = subprocess.run([BIN, mode], input=body.encode(), capture_output=True, check=True)
    out = r.stdout.decode()
    rows = dict(line.split(" ", 1) for line in out.splitlines())
    lm, crp, prior = map(float, rows["parts"].split())
    best, greedy = map(int, rows["sweeps"].split())
    return dict(joint=float(rows["joint"]), lm=lm, crp=crp, prior=prior, best_sweep=best, greedy_sweeps=greedy,
                choice=[int(x) for x in rows["choice"].split()], key=[int(x) for x in rows["key"].split()], letters=rows["letters"], report=out)


def restart_seed(name, seed, restart):
    return int.from_bytes(hashlib.sha256(f"1801-{name}-{seed}-{restart}".encode()).digest()[:8], "big")


def scored(prob, got):
    """T587's letter count, through t610_solve.score."""
    labels = prob["labels"]
    words = [tuple(labels[u] for u in prob["types"][t][got["choice"][t]]) for t in prob["words"]]
    key = {labels[i]: c for i, c in enumerate(got["key"]) if c >= 0}
    lm = collections.namedtuple("Alphabet", "al")(prob["alphabet"])
    s = P.score(words, prob["tw"], prob["truth"], key, [0] * sum(map(len, words)), lm)
    return dict(acc=s["acc_all"], split_match=s["split_all"])


def solve(ctx, prob, name, seed, sweeps, t0, hold=HOLD, greedy=GREEDY, restarts=RESTARTS, swaps=0):
    """One binary run per restart; returns the runs and the index of the one with the highest joint."""
    def one(r):
        t = time.time()
        got = binary("solve", text(prob, sweeps, t0, hold, greedy, restart_seed(name, seed, r), swaps=swaps))
        print(f"  {name} seed {seed} restart {r} T0 {t0} sweeps {sweeps}: joint {got['joint']:.1f} {time.time() - t:.0f}s", file=sys.stderr, flush=True)
        return got
    with ThreadPoolExecutor(ctx.workers) as ex:
        runs = list(ex.map(one, range(restarts)))
    return runs, max(range(restarts), key=lambda i: runs[i]["joint"])


def save(ctx, name, got):
    (ctx.od / "states").mkdir(exist_ok=True)
    (ctx.od / "states" / f"{name}.txt").write_text(got["report"])


def build(ctx):
    sums = {}
    for kind, fn in BUILD.items():
        prob = fn(ctx)
        body = text(prob, 0, 1, 0, 0, 0)
        sums[kind] = dict(sha256=hashlib.sha256(body.encode()).hexdigest(), units=len(prob["units"]), word_types=len(prob["types"]),
                          words=len(prob["words"]), letters_true=len(prob["truth"]), glyphs=prob["glyphs"])
    print(json.dumps(sums, indent=1))


def check1pre(ctx):
    for kind in ("sub", "true", "blind"):
        prob = BUILD[kind](ctx)
        save(ctx, f"start_{kind}", binary("solve", text(prob, 0, 1, 0, 0, restart_seed(kind, 0, 0))))
    prob = BUILD["blind"](ctx)
    t = time.time()
    got = binary("solve", text(prob, BLIND_SWEEPS, BLIND_T0, 0, 0, restart_seed("blind", 0, 0)))
    print(f"blind: {(time.time() - t) / BLIND_SWEEPS:.3f} s per sweep", file=sys.stderr)
    save(ctx, "blind100", got)
    row = dict(sweeps=BLIND_SWEEPS, t0=BLIND_T0, joint=got["joint"], **scored(prob, got))
    (ctx.od / "blind.json").write_text(json.dumps(row, indent=1) + "\n")
    print(json.dumps(row))


def check1(ctx):
    rows, lm = [], None
    for path in sorted((ctx.od / "states").glob("*.txt")):
        kind = "blind" if "blind" in path.stem else "sub" if ("sub" in path.stem or "check2" in path.stem) else "true"
        prob = BUILD[kind](ctx)
        lm = lm or Q.Letters(prob["train"])
        said = dict(line.split(" ", 1) for line in path.read_text().splitlines())
        state = dict(choice=[int(x) for x in said["choice"].split()], key=[int(x) for x in said["key"].split()])
        mine, letters = Q.joint(prob, lm, state["choice"], state["key"])
        again = binary("score", text(prob, 0, 1, 0, 0, 0, state))
        theirs = float(said["joint"])
        rel = max(abs(theirs - mine), abs(again["joint"] - mine)) / abs(mine)
        rows.append(dict(state=path.stem, reported=theirs, rescored=again["joint"], python=mine, relative=rel,
                         letters_equal=letters == said["letters"] == again["letters"], units_in_use=sum(c >= 0 for c in state["key"])))
        print(f"{path.stem}: {theirs:.4f} against {mine:.4f}, relative {rel:.1e}, letters equal {rows[-1]['letters_equal']}")
    worst = max(r["relative"] for r in rows)
    res = dict(bar=1e-6, largest_relative=worst, states=len(rows), passed=worst <= 1e-6 and all(r["letters_equal"] for r in rows), rows=rows)
    (ctx.od / "check1.json").write_text(json.dumps(res, indent=1) + "\n")
    print("check 1:", "passed" if res["passed"] else "FAILED", f"largest relative difference {worst:.1e} over {len(rows)} states")
    return res["passed"]


def dev(ctx):
    prob = dev_problem(ctx)
    rows = []
    for t0, sweeps in GRID:
        runs, best = solve(ctx, prob, "dev", 0, sweeps, t0)
        rows.append(dict(t0=t0, sweeps=sweeps, best_restart=best, joint=runs[best]["joint"], acc=scored(prob, runs[best])["acc"],
                         joints=[r["joint"] for r in runs], accs=[scored(prob, r)["acc"] for r in runs]))
    top = max(r["joint"] for r in rows)
    pick = next(r for r in rows if r["joint"] >= top - NEAR)
    (ctx.od / "dev.json").write_text(json.dumps(dict(chosen=dict(t0=pick["t0"], sweeps=pick["sweeps"]), rows=rows), indent=1) + "\n")
    md = ["# T1801 schedule choice, on the development cipher\n",
          f"True splits given, {len(prob['units'])} unit types, {len(prob['truth']):,} letters. Rule: plan.md. The recovery column plays no part in the choice.\n",
          "| T0 | Annealing sweeps | Best joint | Behind the top (nats) | Letters recovered, best restart |", "|---:|---:|---:|---:|---:|"]
    md += [f"| {r['t0']} | {r['sweeps']} | {r['joint']:,.1f} | {top - r['joint']:,.1f} | {r['acc']:.4f} |" for r in rows]
    md.append(f"\nChosen: **T0 {pick['t0']}, {pick['sweeps']} annealing sweeps**, then {HOLD} sweeps at temperature 1 and up to {GREEDY} argmax sweeps.")
    (ctx.od / "dev.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


def check(ctx, name):
    chosen = json.loads((ctx.od / "dev.json").read_text())["chosen"]
    prob = sub_problem(ctx) if name == "check2" else true_problem(ctx)
    rows = []
    for seed in (0, 1, 2):
        runs, best = solve(ctx, prob, name, seed, chosen["sweeps"], chosen["t0"])
        for i, r in enumerate(runs):
            rows.append(dict(seed=seed, restart=i, picked=i == best, joint=r["joint"], lm=r["lm"], crp=r["crp"], prior=r["prior"],
                             best_sweep=r["best_sweep"], greedy_sweeps=r["greedy_sweeps"], **scored(prob, r)))
        save(ctx, f"{name}_seed{seed}", runs[best])
    (ctx.od / f"{name}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    got = {r["seed"]: r["acc"] for r in rows if r["picked"]}
    passed = got[0] >= BARS[name]
    print(f"{name}: {'passed' if passed else 'FAILED'}: seed 0 recovers {got[0]:.4f} (bar {BARS[name]}); seeds 1, 2: {got[1]:.4f}, {got[2]:.4f}")
    return passed


def stuck(ctx):
    """Post hoc, decides nothing: from each saved check 2 state, which one-unit changes and two-unit swaps raise the joint."""
    prob = sub_problem(ctx)
    lm = Q.Letters(prob["train"])
    rows = []
    for seed in (0, 1, 2):
        said = dict(line.split(" ", 1) for line in (ctx.od / "states" / f"check2_seed{seed}.txt").read_text().splitlines())
        choice, key = ([int(x) for x in said[k].split()] for k in ("choice", "key"))
        here = Q.joint(prob, lm, choice, key)[0]

        def gain(changes):
            moved = list(key)
            for u, c in changes:
                moved[u] = c
            return Q.joint(prob, lm, choice, moved)[0] - here

        used = [u for u, c in enumerate(key) if c >= 0]
        single = [gain([(u, c)]) for u in used for c in range(len(prob["alphabet"])) if c != key[u]]
        swap = [gain([(u, key[v]), (v, key[u])]) for i, u in enumerate(used) for v in used[i + 1:] if key[u] != key[v]]
        rows.append(dict(seed=seed, joint=here, units=len(used), distinct_letters=len({key[u] for u in used}),
                         single_tried=len(single), single_up=sum(g > 0 for g in single), best_single=max(single),
                         swap_tried=len(swap), swap_up=sum(g > 0 for g in swap), best_swap=max(swap)))
        print(json.dumps(rows[-1]), flush=True)
    (ctx.od / "stuck.json").write_text(json.dumps(rows, indent=1) + "\n")


def reference(prob):
    """A state read off the truth: each word type's most common true split that it may take (else its first), and each
    unit's most common true letter under those (else the first letter)."""
    ids = {u: i for i, u in enumerate(prob["labels"])}
    splits, letters = collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter)
    at = 0
    for t, true in zip(prob["words"], prob["tw"]):
        said = prob["truth"][at:at + len(true)]
        at += len(true)
        want = [ids.get(u, ids.get(("W", u[1])) if u[0] in ("U", "B") else None) for u in true]
        if want in prob["types"][t]:
            splits[t][prob["types"][t].index(want)] += 1
            for u, c in zip(want, said):
                letters[u][c if c in prob["alphabet"] else c.translate(O.NORM)] += 1
    choice = [splits[t].most_common(1)[0][0] if splits[t] else 0 for t in range(len(prob["types"]))]
    key = [-1] * len(prob["units"])
    for t, c in enumerate(choice):
        for u in prob["types"][t][c]:
            key[u] = prob["alphabet"].index(letters[u].most_common(1)[0][0]) if letters[u] else 0
    return dict(choice=choice, key=key)


def restarts2(ctx, prob, name):
    """Round 2's 12 restarts: one row each, the best state of each seed saved, the highest joint of all kept."""
    chosen = json.loads((HERE.parent / "results" / "t1801" / "dev.json").read_text())["chosen"]
    rows = []
    for seed in SEEDS2:
        runs, best = solve(ctx, prob, name, seed, chosen["sweeps"], chosen["t0"], swaps=SWAPS)
        for i, r in enumerate(runs):
            rows.append(dict(seed=seed, restart=i, seed_best=i == best, joint=r["joint"], lm=r["lm"], crp=r["crp"], prior=r["prior"],
                             best_sweep=r["best_sweep"], greedy_sweeps=r["greedy_sweeps"],
                             units_in_use=sum(c >= 0 for c in r["key"]), **scored(prob, r)))
        save(ctx, f"{name}_seed{seed}", runs[best])
    kept = max(rows, key=lambda r: r["joint"])
    for r in rows:
        r["kept"] = r is kept
    (ctx.od / f"{name}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    return kept


def check_round2(ctx, name):
    prob = sub_problem(ctx) if name == "check2" else true_problem(ctx)
    kept = restarts2(ctx, prob, name)
    truth = binary("score", text(prob, 0, 1, 0, 0, 0, reference(prob)))
    res = dict(bar=BARS[name], passed=kept["acc"] >= BARS[name], kept=kept, truth_joint=truth["joint"], truth_acc=scored(prob, truth)["acc"])
    (ctx.od / f"{name}.json").write_text(json.dumps(res, indent=1) + "\n")
    print(f"{name}: {'passed' if res['passed'] else 'FAILED'}: seed {kept['seed']} restart {kept['restart']} has the highest joint "
          f"{kept['joint']:.1f} (truth {truth['joint']:.1f}) and recovers {kept['acc']:.4f} (bar {BARS[name]})")
    return res["passed"]


def blind_round2(ctx):
    prob = blind_problem(ctx)
    kept = restarts2(ctx, prob, "blind")
    start = reference(prob)
    built = binary("score", text(prob, 0, 1, 0, 0, 0, start))
    climbed = binary("solve", text(prob, 0, 1, 0, GREEDY, restart_seed("reference", 0, 0), start, swaps=SWAPS))
    save(ctx, "blind_reference", climbed)
    row = lambda g: dict(joint=g["joint"], lm=g["lm"], crp=g["crp"], prior=g["prior"], greedy_sweeps=g["greedy_sweeps"],
                         units_in_use=sum(c >= 0 for c in g["key"]), **scored(prob, g))
    res = dict(kept=kept, reference_as_built=row(built), reference_climbed=row(climbed))
    (ctx.od / "blind.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    repo, bib, work, dl, od = (Path(a).resolve() for a in sys.argv[1:6])
    od.mkdir(parents=True, exist_ok=True)
    ctx = Ctx(repo, bib, dl, work, od, int(sys.argv[6]))
    phase = sys.argv[7]
    if phase in BARS:
        sys.exit(0 if check(ctx, phase) else 3)
    if phase.removeprefix("r2") in BARS:
        sys.exit(0 if check_round2(ctx, phase.removeprefix("r2")) else 3)
    if phase == "check1":
        sys.exit(0 if check1(ctx) else 3)
    dict(build=build, check1pre=check1pre, dev=dev, stuck=stuck, r2blind=blind_round2)[phase](ctx)
