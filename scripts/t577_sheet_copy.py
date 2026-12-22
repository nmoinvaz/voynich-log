"""T577: T535's scribe writing sheet by sheet, copying the cipher already on the open sheet when a Latin word comes round again.
Plan: results/t577/plan.md. Usage: PYTHONHASHSEED=0 python3 -P -s -B t577_sheet_copy.py REPO BIBLES WORK DL OUTDIR SLOTDL"""
import collections, json, multiprocessing, os, random, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t567_sheet_memory as S  # noqa: E402
import vx  # noqa: E402

V, B, C, M, U, S22, SC, T448, P = S.V, S.B, S.C, S.M, S.U, S.S22, S.SC, S.T448, S.P
F, N = C.F, M.N
SEEDS = range(870, 875)
ARMS = {"c100": (1.0, ""), "c050": (.5, "half"), "c000w": (0, "base")}  # chance of copying, output folder
JOBS = [(a, L, s) for a in ARMS for L in "BA" for s in SEEDS]
DESK = {"words": None, "sheets": None, "c": 0}  # words None: T535's own pieces
WORDS, COUNT, md = [], collections.Counter(), []


def place(units, q, seed, f):
    """t521.place, with the scribe copying a word's cipher from the open sheet. Pieces are those of one Latin word at a time."""
    words, c = DESK["words"], DESK["c"]
    s = N.stream(units if words is None else [u for _, ps in words for u in ps], "tab", q)
    scale = SC.mean_len(s[:20000]) / F.VM_[0] / (1 - f)
    sc, join = N.Scribe("tab", q, seed), random.Random(f"fuse {seed}")
    sc.coin = random.Random(f"near {seed}")
    copier = random.Random(f"copy {seed}")
    source = iter(((None, [u]) for u in units) if words is None else words)
    forms, desk, sheet = collections.defaultdict(dict), {}, None
    queue, form, written = collections.deque(), None, []
    T, truth, last = [], [], None
    COUNT.clear()
    for page, sk in enumerate(F.SK_[0]):
        pg = []
        sc.hist = P.collections.deque(maxlen=P.W)
        if words is not None and DESK["sheets"][page] != sheet:
            sheet = DESK["sheets"][page]; desk = forms[sheet]
            if queue: queue, form = collections.deque((u, None) for u, _ in queue), None  # the old sheet is put away
        for n, w in sk:
            lines, cur, cl, count = [], [], 0, 0
            while True:
                fuse = bool(f and cur and join.random() < f)
                if count == n and not fuse: break
                if not queue:
                    try: form, pieces = next(source)
                    except StopIteration: raise RuntimeError("plaintext used up")
                    old = desk.get(form) if form else None
                    copy = old is not None and (c >= 1 or (c > 0 and copier.random() < c))
                    queue = collections.deque(old if copy else [(u, None) for u in pieces]); written = []
                    COUNT["words"] += 1; COUNT["on sheet"] += old is not None; COUNT["copied words"] += copy
                u, given = queue.popleft()
                if not cur: last = None
                x = N.glyphs(sc.word(u, last)) if given is None else given
                if fuse:
                    cur[-1] += x; truth[-1] += u
                else:
                    if cur and cl + len(x) > w * scale:
                        lines.append(cur); cur, cl = [], 0
                        if given is None: x = N.glyphs(sc.word(u, None))
                    cur.append(x); truth.append(u); count += 1
                COUNT["spellings"] += 1; COUNT["copied spellings"] += given is not None
                written.append((u, x))
                if not queue and form: desk[form] = written
                sc.hist.append(x)
                cl += len(x); last = x[-1]
            lines.append(cur); pg.append(lines)
        T.append(pg)
    return T, truth


def generate(memory, arm, L, seed, c, words):
    """S.generate (five-word or whole-sheet habit, binding or shuffled-stack order) with this script's placing."""
    DESK.update(c=c, words=words, sheets=V.plan("sheet", L, seed)[1] if words is not None else None)
    T, info = S.generate(memory, arm, L, seed)
    if words is not None:
        info.update(copied_words=COUNT["copied words"] / COUNT["words"], on_sheet=COUNT["on sheet"] / COUNT["words"],
                    copied_spellings=COUNT["copied spellings"] / COUNT["spellings"], latin_words=COUNT["words"])
    return T, info


def cut_words():
    """The 56,000 letters as Latin words, each cut into pieces of one or two letters by itself."""
    words, n = [], 0
    for w in vx.bible("Latin"):
        t = N.cipher.clean_line(w)[:N.LETTERS - n]
        if not t: continue
        words.append(t); n += len(t)
        if n == N.LETTERS: break
    random.seed(N.SEED)
    return [(w, N.cipher.respace_plaintext(w)) for w in words]


def stem(arm, L, seed): return OUT / ARMS[arm][1] / f"{L}_seed{seed}"


def write(job):
    arm, L, seed = job
    try: T, info = generate("five", "stack", L, seed, ARMS[arm][0], WORDS)
    except RuntimeError as e: return job, {"undecodable": str(e)}
    Path(f"{stem(*job)}.lines.jsonl").write_text(F.dump(T)); Path(f"{stem(*job)}.layout.json").write_text(S22.layout(T))
    return job, info


def score(job):
    x = B.measure(V.read(stem(*job)), job[1])
    x["misses"] = T448.misses(x["t448"], B.VOY[job[1]]["t448"])
    return job, x


def say(*lines):
    md.extend(lines); (OUT / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(lines), flush=True)


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    V.setup()
    F.place = place
    OUT = U.OUT; RES = HERE.parent / "results"
    for _, d in ARMS.values(): (OUT / d).mkdir(parents=True, exist_ok=True)
    res = {"runs": {}, "books": {}}

    def dump(): (OUT / "t577.json").write_text(json.dumps(res, indent=1) + "\n")

    def stop(verdict):
        res["verdict"] = verdict; dump(); print("verdict:", verdict, flush=True); sys.exit()

    def same(T, p): return [F.dump(T) == Path(f"{p}.lines.jsonl").read_text(), S22.layout(T) == Path(f"{p}.layout.json").read_text()]

    say("## T577 controls", "", "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.", "")
    word = lambda ok: f"lines {'byte-identical' if ok[0] else 'DIFFER'}, layout {'byte-identical' if ok[1] else 'DIFFERS'}"
    res["reproduced"] = {}
    for label, args, path in (("five-word memory, binding order, against T535 B seed 610", ("five", "binding", "B", 610), "t535/B_seed610"),
                              ("whole-sheet memory, sheet order, against T567 B seed 820", ("sheet", "stack", "B", 820), "t567/B_seed820")):
        T, info = generate(*args, 0, None)
        res["reproduced"][path] = ok = same(T, RES / path)
        say(f"1. c 0, {label}: {word(ok)} (reader {info['recovered']:.2%}).")
    T = generate("five", "stack", "B", 820, 0, None)[0]
    F.place = P.place; T0 = S.generate("five", "stack", "B", 820)[0]; F.place = place
    res["reproduced"]["unpatched five-word, sheet order, 820"] = ok = [F.dump(T) == F.dump(T0), S22.layout(T) == S22.layout(T0)]
    say(f"1. c 0, five-word memory, sheet order, B seed 820, against T567's unchanged code: {word(ok)}.")
    v = V.sheet_stats({L: U.V[L] for L in "AB"}); res["voynich sheet"] = v
    m, lo, hi = v["boot"]
    ok = f"{m:+.2f}" == "-12.12"
    say(f"2. Voynich through T554's partner-excess code: {m:+.2f} (bootstrap {lo:+.2f} to {hi:+.2f}, {v['sheets']} sheets), "
        f"nesting slope {v['slope']:+.3f}: {'matches' if ok else 'DIFFERS'}.")
    WORDS.extend(cut_words())
    joined = "".join(u for _, ps in WORDS for u in ps)
    res["words"] = {"words": len(WORDS), "types": len({w for w, _ in WORDS}), "pieces": sum(len(ps) for _, ps in WORDS),
                    "T535 pieces": len(U.UNITS["Latin"]), "same letters": joined == "".join(U.UNITS["Latin"])}
    say(f"3. Word-bounded pieces join back to the same {len(joined):,} letters: {res['words']['same letters']}. "
        f"{res['words']['words']:,} Latin words ({res['words']['types']:,} forms), {res['words']['pieces']:,} pieces "
        f"(T535: {res['words']['T535 pieces']:,}).")
    if not (all(all(x) for x in res["reproduced"].values()) and ok and res["words"]["same letters"]): stop("control-failed")
    if sys.argv[7:] == ["controls"]: stop("controls-only")

    pool = multiprocessing.get_context("fork").Pool(2)
    for j, x in pool.imap_unordered(write, JOBS, 1):
        res["runs"]["|".join(map(str, j))] = x; dump(); print("wrote", j, x, flush=True)
    pool.close(); pool.join()
    run = lambda j: res["runs"]["|".join(map(str, j))]
    say("", "4. Tables and reader:", "",
        "| Arm | Section | Seed | Recovered | Shared | Edges changed | Latin words met again on the sheet | Latin words copied | Cipher spellings copied |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|",
        *(f"| {a} | {L} | {s} | " + ("undecodable | - | - | - | - | - |" if "undecodable" in (x := run((a, L, s))) else
          f"{x['recovered']:.2%} | {x['shared']} | {x['edges_changed']} | {x['on_sheet']:.1%} | {x['copied_words']:.1%} | {x['copied_spellings']:.1%} |")
          for a, L, s in JOBS))
    fails = lambda j: "undecodable" in run(j) or run(j)["recovered"] < .99 or run(j)["shared"] or run(j)["edges_changed"]
    bad = [j for j in JOBS if j[0] == "c100" and fails(j)]
    res["flagged"] = ["|".join(map(str, j)) for j in JOBS if j[0] != "c100" and fails(j)]
    say("", f"Controls pass on the verdict texts: {not bad}", f"Descriptive texts flagged: {res['flagged'] or 'none'}")
    if bad: stop("control-failed")

    for L in "AB":
        B.VOY[L] = {"words": SC.words(SC.structure(L))}
        slot, mv = B.SLOT.score(B.VOY[L]["words"]), B.R.measure(U.V[L])
        B.VOY[L].update(t448=mv["t448"], near=mv["near"], split=C.joins(SC.words(U.V[L]))[1], gates=C.D9.gate_measures(B.N.flat(U.V[L])),
                        tok_R=slot["tok_R"], typ_R=slot["typ_R"])
    res["voynich"] = {L: {k: v for k, v in x.items() if k != "words"} for L, x in B.VOY.items()}

    pool = multiprocessing.get_context("fork").Pool(2)  # forked here so the workers hold VOY
    for j, x in pool.imap_unordered(score, [j for j in JOBS if "undecodable" not in run(j)], 1):
        run(j).update(x); dump()
        print("scored", j, len(x["misses"]), x["misses"], round(x["gates"]["edge"], 3), flush=True)
    pool.close(); pool.join()
    for a in ARMS:
        for s in SEEDS:
            if not all(Path(f"{stem(a, L, s)}.lines.jsonl").exists() for L in "AB"): continue
            x = res["books"][f"{a}|{s}"] = V.sheet_stats({L: V.read(stem(a, L, s)) for L in "AB"}); dump()
            print("book", a, s, f"partner {x['partner']:+.2f} slope {x['slope']:+.3f}", flush=True)

    books = [res["books"][f"c100|{s}"] for s in SEEDS]
    rule = res["rule"] = {
        "partner inside, seeds": sum(V.VCI[0] <= x["partner"] <= V.VCI[1] for x in books),
        "slope below nesting, seeds": sum(x["slope"] < V.NEST_MIN for x in books),
        "drift matches": {L: sum("drift" not in run(("c100", L, s))["misses"] for s in SEEDS) for L in "AB"},
        "median misses": {L: statistics.median(len(run(("c100", L, s))["misses"]) for s in SEEDS) for L in "BA"}}
    rest = (rule["slope below nesting, seeds"] == 5 and min(rule["drift matches"].values()) >= 3
            and all(rule["median misses"][L] <= V.OLD_MISSES[L] for L in "AB"))
    n = rule["partner inside, seeds"]
    stop("refuted" if n <= 1 else "favored" if n >= 3 and rest else "undecided")
