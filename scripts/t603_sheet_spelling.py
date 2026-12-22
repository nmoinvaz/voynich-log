"""T603: T577's scribe without copying, reusing the spelling he last used for each letter on the open sheet.
Plan: results/t603/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t603_sheet_spelling.py REPO BIBLES WORK DL OUTDIR SLOTDL [controls]"""
import collections, json, multiprocessing, os, random, statistics, subprocess, sys, types
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t577_sheet_copy as T  # noqa: E402
import t549_glance_habits as G  # noqa: E402

V, B, C, M, N, U, F, P, S, SC, S22, T448 = T.V, T.B, T.C, T.M, T.N, T.U, T.F, T.P, T.S, T.SC, T.S22, T.T448
C_GRID, FIT, SEEDS = (.25, .5, .75, 1.0), range(1010, 1013), range(1013, 1018)
BASE_COMMIT = "b24c332"  # T577's saved no-copy texts
REUSE = {"c": 0, "rnd": None, "memory": {}, "page": 0, "sheet": None, "pending": None}
SC_ = collections.Counter()
md = []


def halves(unit, g):
    """The table spellings that make up word g for this unit, as (role, letter, spelling)."""
    if len(unit) == 1: return [("whole", unit, g)]
    for t in N.TABLES:
        p = N.G[f"prefix_{t}_{unit[0]}"]
        for t2 in N.TABLES:
            s = N.G[f"suffix_{t2}_{unit[1]}"]
            if p + s == g: return [("first", unit[0], p), ("second", unit[1], s)]
    raise RuntimeError(f"{g} is no spelling of {unit}")


def unambiguous(unit, p, s):
    """T461's test on a pair, for two spellings taken off the sheet."""
    g = p + s
    if g in N.cipher.unigram_glyphs: return False
    other = N.cipher.bigram_catalog.get(g)
    if not other: return True
    keys = [(f"prefix_{a}_{unit[0]}", f"suffix_{b}_{unit[1]}") for a in N.TABLES for b in N.TABLES]
    return any(all(x == k for x in other) for k in keys if N.G[k[0]] == p and N.G[k[1]] == s)


def choose(usual, unit, last):
    keys = [("whole", unit)] if len(unit) == 1 else [("first", unit[0]), ("second", unit[1])]
    kept = [REUSE["memory"].get(k) for k in keys]
    if not any(kept) or REUSE["rnd"].random() >= REUSE["c"]: return usual(unit, last), 0, 0
    if all(kept):
        if len(unit) == 1: return kept[0], 1, 1
        if unambiguous(unit, *kept): return "".join(kept), 2, 2
        SC_["ambiguous"] += 1
        return usual(unit, last), 0, 0
    g = usual(unit, last)
    mine = [x for _, _, x in halves(unit, g)]
    new = [k or x for k, x in zip(kept, mine)]
    if unambiguous(unit, *new): return "".join(new), 1, 2
    SC_["ambiguous"] += 1
    return g, 0, 0


def hook():
    base = N.Scribe.__mro__[1]
    plain = base.word

    def word(self, unit, last):
        if not REUSE["c"] or getattr(self, "hist", None) is None: return plain(self, unit, last)
        usual = lambda u, l: plain(self, u, l)
        old = REUSE["pending"]
        if old and old[0] == unit and last is None:  # the same word again, moved to a new line
            if old[2]: return old[1]
            g = usual(unit, None); REUSE["pending"] = unit, g, 0, 0
            return g
        g, used, of = choose(usual, unit, last)
        REUSE["pending"] = unit, g, used, of
        return g

    base.word = word


class Page(collections.deque):
    """The scribe's five words in view. A new one is made at each page; each word written is noted for the sheet."""
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        if T.DESK["sheets"] is None: return
        sheet = T.DESK["sheets"][REUSE["page"]]; REUSE["page"] += 1
        if sheet != REUSE["sheet"]: REUSE.update(sheet=sheet, memory={})

    def append(self, x):
        super().append(x)
        if not REUSE["c"]: return
        unit, g, used, _ = REUSE["pending"]; REUSE["pending"] = None
        SC_["units"] += 1; SC_["letters"] += len(unit); SC_["letters reused"] += used
        SC_["all reused"] += used == len(unit); SC_["some reused"] += 0 < used < len(unit)
        for role, letter, s in halves(unit, g): REUSE["memory"][role, letter] = s


S.collections = types.SimpleNamespace(deque=Page, defaultdict=collections.defaultdict, Counter=collections.Counter)


def generate(L, seed, c):
    REUSE.update(c=c, rnd=random.Random(f"reuse {seed}"), memory={}, page=0, sheet=None, pending=None); SC_.clear()
    X, info = T.generate("five", "stack", L, seed, 0, T.WORDS)
    if c:
        assert REUSE["page"] == len(T.DESK["sheets"]) and SC_["units"] == T.COUNT["spellings"]
        info.update(units=SC_["units"], reused=SC_["all reused"] / SC_["units"], reused_one_half=SC_["some reused"] / SC_["units"],
                    letters_reused=SC_["letters reused"] / SC_["letters"], ambiguous=SC_["ambiguous"])
    return X, info


def key(job): return f"{job[0]:g}|{job[1]}|{job[2]}"


def stem(job, chosen):
    c, L, seed = job
    return OUT / f"{L}_seed{seed}" if c == chosen and seed in SEEDS else OUT / "arms" / f"c{round(c * 100):03d}_{L}_seed{seed}"


def write(arg):
    job, path = arg
    c, L, seed = job
    try: X, info = generate(L, seed, c)
    except RuntimeError as e: return job, {"undecodable": str(e)}
    Path(f"{path}.lines.jsonl").write_text(F.dump(X)); Path(f"{path}.layout.json").write_text(S22.layout(X))
    return job, info


def score(arg):
    job, path = arg
    L = job[1]
    x = B.measure(V.read(path), L)
    x["misses"] = T448.misses(x["t448"], B.VOY[L]["t448"])
    x["same_twice"] = G.openings(G.view(G.load(path), L)[1], L)["word"]
    return job, x


def book(arg):
    k, paths = arg
    return k, V.sheet_stats({L: V.read(p) for L, p in paths.items()})


def say(*lines):
    md.extend(lines); (OUT / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(lines), flush=True)


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    V.setup()
    hook()
    F.place = T.place
    OUT = U.OUT
    (OUT / "arms").mkdir(parents=True, exist_ok=True)
    res = json.loads((OUT / "t603.json").read_text()) if (OUT / "t603.json").exists() else {"runs": {}, "books": {}}

    def dump(): (OUT / "t603.json").write_text(json.dumps(res, indent=1) + "\n")

    def stop(verdict):
        res["verdict"] = verdict; dump(); print("verdict:", verdict, flush=True); sys.exit()

    T.WORDS.extend(T.cut_words())
    if "reproduced" not in res or not all(res["reproduced"].values()):
        say("## T603 controls", "", "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.", "")
        saved = lambda f: subprocess.run(["git", "-C", str(HERE), "show", f"{BASE_COMMIT}:results/t577/base/{f}"],
                                         capture_output=True, text=True, check=True).stdout
        res["reproduced"] = {}
        for L in "BA":
            for i in T.SEEDS:
                X, info = generate(L, i, 0)
                same = [F.dump(X) == saved(f"{L}_seed{i}.lines.jsonl"), S22.layout(X) == saved(f"{L}_seed{i}.layout.json")]
                res["reproduced"][f"{L} {i}"] = all(same); dump()
                say(f"1. c 0 against T577's no-copy {L} seed {i}: lines {'byte-identical' if same[0] else 'DIFFER'}, layout "
                    f"{'byte-identical' if same[1] else 'DIFFERS'} (reader {info['recovered']:.2%}).")
        v = V.sheet_stats({L: U.V[L] for L in "AB"}); res["voynich sheet"] = v
        m, lo, hi = v["boot"]
        ok = res["partner code matches"] = f"{m:+.2f}" == "-12.12"
        say(f"2. Voynich through T554's partner-excess code: {m:+.2f} (bootstrap {lo:+.2f} to {hi:+.2f}, {v['sheets']} sheets), "
            f"nesting slope {v['slope']:+.3f}: {'matches' if ok else 'DIFFERS'}.")
    else:
        md.extend((OUT / "controls.md").read_text().split("\n3. ")[0].rstrip().split("\n"))
    if not (all(res["reproduced"].values()) and res["partner code matches"]): stop("control-failed")
    if sys.argv[7:] == ["controls"]: stop("controls-only")

    for L in "AB":
        B.VOY[L] = {"words": SC.words(SC.structure(L))}
        slot, mv = B.SLOT.score(B.VOY[L]["words"]), B.R.measure(U.V[L])
        B.VOY[L].update(t448=mv["t448"], near=mv["near"], split=C.joins(SC.words(U.V[L]))[1], gates=C.D9.gate_measures(B.N.flat(U.V[L])),
                        tok_R=slot["tok_R"], typ_R=slot["typ_R"])
        B.VOY[L]["same_twice"] = G.openings(G.view(U.V[L], L)[1], L)["word"]
    res["voynich"] = {L: {k: v for k, v in x.items() if k != "words"} for L, x in B.VOY.items()}
    pool = multiprocessing.get_context("fork").Pool(2)  # forked here so the workers hold VOY, the hook and the Latin words

    def run(j): return res["runs"][key(j)]

    def stage(jobs, chosen):
        todo = [(j, stem(j, chosen)) for j in jobs if not ("recovered" in res["runs"].get(key(j), {}) and Path(f"{stem(j, chosen)}.lines.jsonl").exists())]
        for j, x in pool.imap_unordered(write, todo, 1):
            res["runs"][key(j)] = x; dump()
            print("wrote", key(j), {k: x[k] for k in ("recovered", "reused", "reused_one_half", "ambiguous") if k in x} or x, flush=True)

    def scores(jobs, chosen):
        todo = [(j, stem(j, chosen)) for j in jobs if "undecodable" not in run(j) and "misses" not in run(j)]
        for j, x in pool.imap_unordered(score, todo, 1):
            run(j).update(x); dump()
            print("scored", key(j), len(x["misses"]), x["misses"], "near", round(x["near"], 3), "mi", round(x["t448"]["wordmi"], 3), flush=True)

    fails = lambda j: "undecodable" in run(j) or run(j)["recovered"] < .99 or run(j)["shared"] or run(j)["edges_changed"]
    fit = [(c, "B", i) for c in C_GRID for i in FIT]
    stage(fit, None)
    scores(fit, None)
    eligible = [c for c in C_GRID if not any(fails((c, "B", i)) for i in FIT)]
    res["fit"] = {f"{c:g}": {"median misses": statistics.median(len(run((c, "B", i))["misses"]) for i in FIT),
                             "total misses": sum(len(run((c, "B", i))["misses"]) for i in FIT),
                             "lowest reader": min(run((c, "B", i))["recovered"] for i in FIT), "eligible": c in eligible}
                  for c in C_GRID if all("misses" in run((c, "B", i)) for i in FIT)}
    if not eligible: stop("control-failed")
    chosen = min(eligible, key=lambda c: (res["fit"][f"{c:g}"]["median misses"], res["fit"][f"{c:g}"]["total misses"], c))
    res["chosen"] = chosen; dump()
    print("chosen c", chosen, res["fit"], flush=True)

    ver = [(c, L, i) for c in sorted(C_GRID, key=lambda c: c != chosen) for L in "BA" for i in SEEDS]
    stage([j for j in ver if j[0] == chosen], chosen)
    bad = [j for j in ver if j[0] == chosen and fails(j)]
    say("", f"3. Reader on the ten verdict texts at the chosen c {chosen:g}: lowest "
        f"{min(run(j).get('recovered', 0) for j in ver if j[0] == chosen):.2%}; pass: {not bad}.")
    if bad: stop("control-failed")
    base = [(0, L, i) for L in "BA" for i in SEEDS]  # descriptive
    stage([j for j in ver if j[0] != chosen] + base, chosen)
    res["flagged"] = [key(j) for j in ver + fit + base if j[0] != chosen and fails(j)]
    say(f"Other texts flagged: {res['flagged'] or 'none'}.")
    scores(ver + base, chosen)

    jobs = [(f"{c:g}|{i}", {L: stem((c, L, i), chosen) for L in "AB"}) for c in (*C_GRID, 0) for i in SEEDS
            if all("undecodable" not in run((c, L, i)) for L in "AB")]
    for k, x in pool.imap_unordered(book, [j for j in jobs if j[0] not in res["books"]], 1):
        res["books"][k] = x; dump(); print("book", k, f"partner {x['partner']:+.2f} slope {x['slope']:+.3f}", flush=True)
    pool.close(); pool.join()

    books = [res["books"][f"{chosen:g}|{i}"] for i in SEEDS]
    mid = lambda c, L, f: statistics.median(f(run((c, L, i))) for i in SEEDS)
    near = {L: mid(chosen, L, lambda x: x["near"]) for L in "AB"}
    rule = res["rule"] = {
        "partner inside, seeds": sum(V.VCI[0] <= x["partner"] <= V.VCI[1] for x in books),
        "near median": near, "near within 25%": {L: abs(near[L] - B.VOY[L]["near"]) <= .25 * B.VOY[L]["near"] for L in "AB"},
        "wordmi in band, seeds": {L: sum("wordmi" not in run((chosen, L, i))["misses"] for i in SEEDS) for L in "AB"},
        "partner median by c": {f"{c:g}": statistics.median(res["books"][f"{c:g}|{i}"]["partner"] for i in SEEDS) for c in C_GRID}}
    favored = rule["partner inside, seeds"] >= 3 and all(rule["near within 25%"].values()) and min(rule["wordmi in band, seeds"].values()) >= 3
    t577 = json.loads((HERE.parent / "results/t577/t577.json").read_text())["books"]
    bar = statistics.median(t577[f"c100|{i}"]["partner"] for i in T.SEEDS)
    rule["T577 partner median"] = bar
    stop("favored" if favored else "refuted" if min(rule["partner median by c"].values()) >= bar else "undecided")
