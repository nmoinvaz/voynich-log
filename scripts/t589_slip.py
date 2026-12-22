"""T589: T577's scribe copying from the open sheet, with a slip of the pen now and then on a copied word. Plan: results/t589/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t589_slip.py REPO BIBLES WORK DL OUTDIR SLOTDL [controls]"""
import collections, json, multiprocessing, os, random, statistics, sys, types
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t577_sheet_copy as T  # noqa: E402
import t549_glance_habits as G  # noqa: E402

V, B, C, M, N, U, F, SC, S22, T448 = T.V, T.B, T.C, T.M, T.N, T.U, T.F, T.SC, T.S22, T.T448
S_GRID, FIT, SEEDS = (.1, .25, .5), range(940, 943), range(943, 948)
SLIP = {"s": 0, "rnd": None}
SC_ = collections.Counter()  # copied cipher words and what happened to them
md = []


def readings(g):
    """The letters the reader on the desk can take one cipher word for, the changed final glyph undone."""
    return {a for a, _, _ in M.R.candidates(g)[0]}


def columns(unit, given):
    """The columns a written word came from, and its glyphs as the table spells it."""
    if len(unit) == 1: codes = [((t,), N.glyphs(N.G[f"unigram_{t}_{unit}"])) for t in N.TABLES]
    else: codes = [((a, b), N.glyphs(N.G[f"prefix_{a}_{unit[0]}"] + N.G[f"suffix_{b}_{unit[1]}"])) for a in N.TABLES for b in N.TABLES]
    for c in codes:
        if c[1] == given: return c
    hits = [c for c in codes if len(c[1]) == len(given) and c[1][:-1] == given[:-1]]  # the scribe had changed its last glyph
    assert hits, (unit, given)
    return hits[0]


def respell(unit, given):
    """The copied word with one letter's spelling taken from another column of the tables, or None."""
    w, rnd = N.cipher.CARD_WEIGHTS[False], SLIP["rnd"]
    own, base = columns(unit, given)
    old = "".join(base)
    if len(unit) == 1:
        choices = [(0, [(w[t], N.G[f"unigram_{t}_{unit}"]) for t in N.TABLES if t != own[0]])]
    else:
        def half(h):
            out = []
            for t in N.TABLES:
                if t == own[h]: continue
                p, q = f"prefix_{t if h == 0 else own[0]}_{unit[0]}", f"suffix_{t if h == 1 else own[1]}_{unit[1]}"
                g = N.G[p] + N.G[q]
                if g not in N.cipher.unigram_glyphs and not any(x != (p, q) for x in N.cipher.bigram_catalog.get(g, ())):
                    out.append((w[t], g))
            return out

        h = rnd.randrange(2); choices = [(h, half(h)), (1 - h, half(1 - h))]
    for h, c in choices:
        c = [(k, g) for k, g in c if g != old and N.glyphs(g) != given and k > 0]
        if not c: continue
        new = N.glyphs(rnd.choices([g for _, g in c], [k for k, _ in c])[0])
        # a changed final glyph stays when the other half slips and the reader can still undo it
        if len(unit) == 2 and h == 0 and given != base and given[-1] in U.undoable(new): new = new[:-1] + (given[-1],)
        return new


class Queue(collections.deque):
    """T577's queue of pieces still to write; a copied spelling may slip as it is taken."""
    def popleft(self):
        unit, given = super().popleft()
        if given is None: return unit, given
        SC_["copied"] += 1
        if SLIP["s"] and SLIP["rnd"].random() < SLIP["s"]:
            new = respell(unit, given)
            if new is None: SC_["failed"] += 1
            else:
                SC_["slipped"] += 1; SC_["misread"] += unit not in readings(new)
                assert new != given
                given = new
        return unit, given


T.collections = types.SimpleNamespace(deque=Queue, defaultdict=collections.defaultdict, Counter=collections.Counter)


def generate(L, seed, s):
    SLIP.update(s=s, rnd=random.Random(f"slip {seed}")); SC_.clear()
    X, info = T.generate("five", "stack", L, seed, 1.0, T.WORDS)
    info.update(copied=SC_["copied"], slipped=SC_["slipped"], failed=SC_["failed"], misread=SC_["misread"],
                slipped_share=SC_["slipped"] / SC_["copied"])
    assert SC_["copied"] >= T.COUNT["copied spellings"]
    return X, info


def key(job): return f"{job[0]:g}|{job[1]}|{job[2]}"


def stem(job, chosen):
    s, L, seed = job
    return OUT / f"{L}_seed{seed}" if s == chosen and seed in SEEDS else OUT / "arms" / f"s{round(s * 100):03d}_{L}_seed{seed}"


def write(arg):
    job, path = arg
    s, L, seed = job
    try: X, info = generate(L, seed, s)
    except RuntimeError as e: return job, {"undecodable": str(e)}
    Path(f"{path}.lines.jsonl").write_text(F.dump(X)); Path(f"{path}.layout.json").write_text(S22.layout(X))
    return job, info


def same_twice(path, L):
    return G.openings(G.view(G.load(path), L)[1], L)["word"]


def score(arg):
    job, path = arg
    L = job[1]
    x = B.measure(V.read(path), L)
    x["misses"] = T448.misses(x["t448"], B.VOY[L]["t448"])
    x["same_twice"] = same_twice(path, L)
    return job, x


def book(arg):
    k, paths = arg
    return k, V.sheet_stats({L: V.read(p) for L, p in paths.items()})


def say(*lines):
    md.extend(lines); (OUT / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(lines), flush=True)


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    V.setup()
    F.place = T.place
    OUT = U.OUT; RES = HERE.parent / "results"
    (OUT / "arms").mkdir(parents=True, exist_ok=True)
    res = json.loads((OUT / "t589.json").read_text()) if (OUT / "t589.json").exists() else {"runs": {}, "books": {}}

    def dump(): (OUT / "t589.json").write_text(json.dumps(res, indent=1) + "\n")

    def stop(verdict):
        res["verdict"] = verdict; dump(); print("verdict:", verdict, flush=True); sys.exit()

    say("## T589 controls", "", "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.", "")
    T.WORDS.extend(T.cut_words())
    X, info = generate("B", 870, 0)
    old = RES / "t577" / "B_seed870"
    same = [F.dump(X) == Path(f"{old}.lines.jsonl").read_text(), S22.layout(X) == Path(f"{old}.layout.json").read_text()]
    res["reproduced"] = same
    say(f"1. s 0 against T577 B seed 870: lines {'byte-identical' if same[0] else 'DIFFER'}, layout "
        f"{'byte-identical' if same[1] else 'DIFFERS'} (reader {info['recovered']:.2%}, {info['copied']:,} copied cipher words).")
    v = V.sheet_stats({L: U.V[L] for L in "AB"}); res["voynich sheet"] = v
    m, lo, hi = v["boot"]
    ok = f"{m:+.2f}" == "-12.12"
    say(f"2. Voynich through T554's partner-excess code: {m:+.2f} (bootstrap {lo:+.2f} to {hi:+.2f}, {v['sheets']} sheets), "
        f"nesting slope {v['slope']:+.3f}: {'matches' if ok else 'DIFFERS'}.")
    ref = res["same_twice_reference"] = {f"c100|{L}|{i}": same_twice(RES / "t577" / f"{L}_seed{i}", L) for L in "AB" for i in T.SEEDS}
    for L in "AB":  # T577's no-copy baseline texts are not on main, so they are written again
        for i in T.SEEDS:
            p = OUT / "arms" / f"nocopy_{L}_seed{i}"
            if not Path(f"{p}.lines.jsonl").exists():
                SLIP.update(s=0); X = T.generate("five", "stack", L, i, 0, T.WORDS)[0]
                Path(f"{p}.lines.jsonl").write_text(F.dump(X)); Path(f"{p}.layout.json").write_text(S22.layout(X))
            ref[f"c000w|{L}|{i}"] = same_twice(p, L)
    say(f"   Side check, same word twice running on T577 seed 870: c 1.0 A {ref['c100|A|870']:.2f} B {ref['c100|B|870']:.2f}; "
        f"no copying A {ref['c000w|A|870']:.2f} B {ref['c000w|B|870']:.2f}.")
    if not (all(same) and ok): stop("control-failed")
    if sys.argv[7:] == ["controls"]: stop("controls-only")

    for L in "AB":
        B.VOY[L] = {"words": SC.words(SC.structure(L))}
        slot, mv = B.SLOT.score(B.VOY[L]["words"]), B.R.measure(U.V[L])
        B.VOY[L].update(t448=mv["t448"], near=mv["near"], split=C.joins(SC.words(U.V[L]))[1], gates=C.D9.gate_measures(B.N.flat(U.V[L])),
                        tok_R=slot["tok_R"], typ_R=slot["typ_R"])
    res["voynich"] = {L: {k: v for k, v in x.items() if k != "words"} for L, x in B.VOY.items()}
    pool = multiprocessing.get_context("fork").Pool(2)  # forked here so the workers hold VOY and the Latin words

    def run(j): return res["runs"][key(j)]

    def stage(jobs, chosen):
        todo = [(j, stem(j, chosen)) for j in jobs if not ("recovered" in res["runs"].get(key(j), {}) and Path(f"{stem(j, chosen)}.lines.jsonl").exists())]
        for j, x in pool.imap_unordered(write, todo, 1):
            res["runs"][key(j)] = x; dump()
            print("wrote", key(j), {k: x[k] for k in ("recovered", "copied_words", "slipped_share", "failed", "misread") if k in x} or x, flush=True)

    def scores(jobs, chosen):
        todo = [(j, stem(j, chosen)) for j in jobs if "undecodable" not in run(j) and "misses" not in run(j)]
        for j, x in pool.imap_unordered(score, todo, 1):
            run(j).update(x); dump()
            print("scored", key(j), len(x["misses"]), x["misses"], "near", round(x["near"], 3), "mi", round(x["t448"]["wordmi"], 3), flush=True)

    fails = lambda j: "undecodable" in run(j) or run(j)["recovered"] < .99 or run(j)["misread"] or run(j)["shared"] or run(j)["edges_changed"]
    fit = [(s, "B", i) for s in S_GRID for i in FIT]
    stage(fit, None)
    scores([j for j in fit], None)
    eligible = [s for s in S_GRID if not any(fails((s, "B", i)) for i in FIT)]
    res["fit"] = {f"{s:g}": {"median misses": statistics.median(len(run((s, "B", i))["misses"]) for i in FIT),
                             "total misses": sum(len(run((s, "B", i))["misses"]) for i in FIT),
                             "lowest reader": min(run((s, "B", i))["recovered"] for i in FIT), "eligible": s in eligible}
                  for s in S_GRID if all("misses" in run((s, "B", i)) for i in FIT)}
    if not eligible: stop("control-failed")
    chosen = min(eligible, key=lambda s: (res["fit"][f"{s:g}"]["median misses"], res["fit"][f"{s:g}"]["total misses"], s))
    res["chosen"] = chosen; dump()
    print("chosen s", chosen, res["fit"], flush=True)

    ver = [(s, L, i) for s in sorted(S_GRID, key=lambda s: s != chosen) for L in "BA" for i in SEEDS]
    stage(ver, chosen)
    bad = [j for j in ver if j[0] == chosen and fails(j)]
    res["flagged"] = [key(j) for j in ver + fit if j[0] != chosen and fails(j)]
    say("", "3. Reader and slips (chosen s " + f"{chosen:g}" + "):", "",
        "| s | Section | Seed | Recovered | Slipped spellings read wrong | Latin words copied | Copied cipher words | Slipped | No other spelling |",
        "|---:|---|---:|---:|---:|---:|---:|---:|---:|",
        *(f"| {j[0]:g} | {j[1]} | {j[2]} | " + ("undecodable | - | - | - | - | - |" if "undecodable" in (x := run(j)) else
          f"{x['recovered']:.2%} | {x['misread']} | {x['copied_words']:.1%} | {x['copied']:,} | {x['slipped_share']:.1%} | {x['failed']} |")
          for j in fit + ver))
    say("", f"Controls pass on the verdict texts: {not bad}", f"Other texts flagged: {res['flagged'] or 'none'}")
    if bad: stop("control-failed")
    scores(ver, chosen)

    jobs = [(f"{s:g}|{i}", {L: stem((s, L, i), chosen) for L in "AB"}) for s in S_GRID for i in SEEDS
            if all("undecodable" not in run((s, L, i)) for L in "AB")]
    for k, x in pool.imap_unordered(book, [j for j in jobs if j[0] not in res["books"]], 1):
        res["books"][k] = x; dump(); print("book", k, f"partner {x['partner']:+.2f} slope {x['slope']:+.3f}", flush=True)
    pool.close(); pool.join()

    books = [res["books"][f"{chosen:g}|{i}"] for i in SEEDS]
    mid = lambda s, L, f: statistics.median(f(run((s, L, i))) for i in SEEDS)
    near = {L: mid(chosen, L, lambda x: x["near"]) for L in "AB"}
    rule = res["rule"] = {
        "partner inside, seeds": sum(V.VCI[0] <= x["partner"] <= V.VCI[1] for x in books),
        "near median": near, "near within 25%": {L: abs(near[L] - B.VOY[L]["near"]) <= .25 * B.VOY[L]["near"] for L in "AB"},
        "wordmi in band, seeds": {L: sum("wordmi" not in run((chosen, L, i))["misses"] for i in SEEDS) for L in "AB"},
        "partner median by s": {f"{s:g}": statistics.median(res["books"][f"{s:g}|{i}"]["partner"] for i in SEEDS) for s in S_GRID}}
    favored = rule["partner inside, seeds"] >= 3 and all(rule["near within 25%"].values()) and min(rule["wordmi in band, seeds"].values()) >= 3
    t577 = json.loads((RES / "t577/t577.json").read_text())["books"]
    bar = statistics.median(t577[f"c100|{i}"]["partner"] for i in T.SEEDS)
    rule["T577 partner median"] = bar
    stop("favored" if favored else "refuted" if min(rule["partner median by s"].values()) >= bar else "undecided")
