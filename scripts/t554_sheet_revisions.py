"""T554: T535's scribe revising his tables before each bifolio he takes from a shuffled stack. Plan: results/t554/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t554_sheet_revisions.py REPO BIBLES WORK DL OUTDIR SLOTDL [controls|score]"""
import collections, json, multiprocessing, os, random, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t535_combined_edge as B  # noqa: E402
from t130_133 import zl_lines  # noqa: E402
from t282_sheets import load, sheets, boot, MINW  # noqa: E402
from t292_singulion import analyse  # noqa: E402
from t300_nest2 import layout, strata, slope, groups_for  # noqa: E402
from t301_partner_d2 import D2  # noqa: E402

C, K, M, U, S22, SC, T448 = B.C, B.K, B.M, B.U, B.S22, B.SC, B.T448
H, R_QUIRE, FUSE = B.CELL["h"], B.CELL["r"], B.CELL["f"]
SEEDS, OLD_SEEDS = range(740, 745), range(610, 615)
ARMS = ("sheet", "stack")  # per-sheet tables; per-quire tables in the same stack order
JOBS = [(a, L, s) for a in ARMS for L in "BA" for s in SEEDS]
VCI, NEST_MIN, OLD_MISSES = (-16.59, -7.72), 6.47, {"B": 1, "A": 2}
PAGES, QUIRE, SK0, W303, md = {}, {}, {}, {}, []


def setup():
    C.setup(); K.T8.edits = K.edits
    repo = Path(sys.argv[1]).resolve()
    for L in "AB":
        PAGES[L] = list(dict.fromkeys(pg for lang, pg, *_ in zl_lines(repo) if lang == L))
        QUIRE[L], SK0[L] = list(M.QUIRES[L]), U.SK[L]
        assert len(PAGES[L]) == len(SK0[L]) == len(QUIRE[L])
    words, info, order, pos = load(repo)
    langs = {k: info[k].get("L", "?") for k in words}
    lay = layout(words, info, order)
    W303.update(words=words, info=info, pos=pos, langs=langs, lay=lay, st=strata(lay), sh=sheets(words, info, pos, langs),
                keep=[k for k in order if len(words[k]) >= MINW and langs[k] in "AB"])


def key_of(page):
    n = page[1:].split("r")[0].split("v")[0]
    return int(n), page[1 + len(n)]


def sheet_of(page):
    h = W303["info"][key_of(page)]
    return h["Q"], int(h["B"])


def stack(seed):
    """T303's loose-sheet shuffle: a rank for each sheet within its quire."""
    lay, rnd, rk = W303["lay"], random.Random(seed), {}
    for q in sorted({v[0] for v in lay.values()}):
        ss = sorted({v[2] for v in lay.values() if v[0] == q}); rnd.shuffle(ss); rk.update({(q, s): i + 1 for i, s in enumerate(ss)})
    return rk


def plan(arm, L, seed):
    """Pages in writing order, and the table set on the desk for each."""
    order = list(range(len(PAGES[L])))
    if arm != "binding":
        rk = stack(seed)

        def key(i):
            page = PAGES[L][i]; h = W303["info"][key_of(page)]
            half = 0 if h["F"] in "abcdef" else 1
            return QUIRE[L][i], rk[sheet_of(page)], 2 * half + (key_of(page)[1] == "v"), i

        order.sort(key=key)
    if arm != "sheet": return order, [QUIRE[L][i] for i in order]
    ids = {}
    return order, [ids.setdefault(sheet_of(PAGES[L][i]), len(ids)) for i in order]


def draws(arm, L, n, size):
    """Edit draws per column before each table set."""
    k, quires = round(R_QUIRE * size), QUIRE[L][-1] + 1
    if arm != "sheet": return [k] * (n - 1)
    total = (quires - 1) * k
    return [i * total // (n - 1) - (i - 1) * total // (n - 1) for i in range(1, n)]


def generate(arm, L, seed):
    K.EDGE = True; M.DESKS.clear()
    order, units = plan(arm, L, seed)
    sizes = {sum(M.column(c) == role for c in M.BASE) for role in M.ROLES}
    assert len(sizes) == 1
    size = sizes.pop()
    rnd, count, tabs = random.Random(f"t512-{seed}"), collections.Counter(), [M.BASE]
    for k in draws(arm, L, max(units) + 1, size):
        tabs.append(M.revise(tabs[-1], k / size, rnd, count) if k else tabs[-1])
    made = {}
    ds = [made.setdefault(id(t), M.Desk(t)) for t in tabs]
    M.QUIRES[L], U.SK[L] = units, [SK0[L][i] for i in order]
    M.DESKS["revise", L, R_QUIRE, seed] = ds, count
    try:
        T, truth = C.gen(L, H, R_QUIRE, FUSE, seed)
        info = {"recovered": M.recover(T, truth, L, ds), "shared": S22.shared(ds), "sets": len(ds),
                "edges_changed": sum(K.ends(s) != K.ends(M.BASE[c]) for d in ds for c, s in d.G.items()),
                "codes_changed": sum(s != M.BASE[c] for c, s in ds[-1].G.items()), "tried": count["tried"], "stuck": count["stuck"]}
    finally:
        M.QUIRES[L], U.SK[L] = QUIRE[L], SK0[L]; M.DESKS.clear()
    bound = [None] * len(T)
    for page, i in zip(T, order): bound[i] = page
    return bound, info


def stem(job):
    arm, L, seed = job
    return (OUT if arm == "sheet" else OUT / arm) / f"{L}_seed{seed}"


def write(job):
    try: T, info = generate(*job)
    except RuntimeError as e: return job, {"undecodable": str(e)}
    Path(f"{stem(job)}.lines.jsonl").write_text(C.F.dump(T)); Path(f"{stem(job)}.layout.json").write_text(S22.layout(T))
    return job, info


def read(p):
    lines = iter([[tuple(w) for w in json.loads(x)] for x in Path(f"{p}.lines.jsonl").read_text().splitlines()])
    layout_text = Path(f"{p}.layout.json").read_text()
    T = [[[next(lines) for _ in para] for para in page] for page in json.loads(layout_text)]
    assert next(lines, None) is None and S22.layout(T) == layout_text
    return T


def sheet_stats(book):
    """T303's partner-leaf excess and nesting slope for {section: pages in binding order}."""
    words, langs, keep, lay = collections.defaultdict(list), W303["langs"], W303["keep"], W303["lay"]
    for L, T in book.items():
        for name, page in zip(PAGES[L], SC.page_words(T)):
            assert langs[key_of(name)] == L
            words[key_of(name)] += page
    W = {k: words[k] for k in keep}
    rows = analyse(W, langs, W303["pos"], W303["sh"], D2({L: [W[k] for k in keep if langs[k] == L] for L in "AB"}))
    g, _ = groups_for(W, lay, W303["st"])
    xs = [r["x"] for r in rows]
    return {"partner": statistics.mean(xs), "slope": slope(list(g.values())), "boot": boot(xs), "sheets": len(rows),
            **{f"partner_{L}": statistics.mean(r["x"] for r in rows if r["L"] == L) for L in "AB"},
            **{f"slope_{L}": slope([v for k, v in g.items() if k[1] == L]) for L in "AB"}}


def score(job):
    arm, L, seed = job
    x = B.measure(read(stem(job)), L)
    x["misses"] = T448.misses(x["t448"], B.VOY[L]["t448"])
    return job, x


def say(*lines):
    md.extend(lines); (OUT / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(lines), flush=True)


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    setup()
    OUT = U.OUT; (OUT / "stack").mkdir(parents=True, exist_ok=True); RES = HERE.parent / "results"
    res = {"runs": {}, "books": {}}

    def dump(): (OUT / "t554.json").write_text(json.dumps(res, indent=1) + "\n")

    def stop(verdict):
        res["verdict"] = verdict; dump(); print("verdict:", verdict, flush=True); sys.exit()

    if sys.argv[7:] == ["score"]:  # score the texts already written and checked
        res = json.loads((OUT / "t554.json").read_text())
        assert all("recovered" in x for x in res["runs"].values()) and len(res["runs"]) == len(JOBS)
    else:
        say("## T554 controls", "", "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.", "")

        rows = lambda p: [x for x in p.read_text().splitlines() if x.startswith("|")]
        old, new = rows(RES / "t303.md"), rows(OUT / "t303_rerun.md")
        res["t303 rerun"] = {"rows": len(old) - 2, "identical": sum(a == b for a, b in zip(old[2:], new[2:])), "same": old == new}
        say(f"1. T303 rerun: {res['t303 rerun']['identical']}/{res['t303 rerun']['rows']} rows identical to `results/t303.md`.")

        v = sheet_stats({L: U.V[L] for L in "AB"}); res["voynich sheet"] = v
        m, lo, hi = v["boot"]
        ok = (f"{m:+.2f} {v['slope']:+.3f} {lo:.2f} {hi:.2f}" == f"-12.12 +1.689 {VCI[0]:.2f} {VCI[1]:.2f}")
        say(f"2. Voynich through this mapping: partner excess {m:+.2f} (bootstrap {lo:+.2f} to {hi:+.2f}, {v['sheets']} sheets), "
            f"nesting slope {v['slope']:+.3f}: {'matches T303 and T301' if ok else 'DIFFERS'}.")

        T, info = generate("binding", "B", 610)
        same = [C.F.dump(T) == (RES / "t535/B_seed610.lines.jsonl").read_text(), S22.layout(T) == (RES / "t535/B_seed610.layout.json").read_text()]
        res["reproduced"] = same
        say(f"3. Per-quire revisions in binding order against T535 B seed 610: lines {'byte-identical' if same[0] else 'DIFFER'}, "
            f"layout {'byte-identical' if same[1] else 'DIFFERS'} (reader {info['recovered']:.2%}).")
        if not (res["t303 rerun"]["same"] and ok and all(same)): stop("control-failed")

        res["design"] = {}
        for L in "AB":
            n = len(set(plan("sheet", L, SEEDS[0])[1])); d = draws("sheet", L, n, 138)
            res["design"][L] = {"pages": len(PAGES[L]), "quire sets": QUIRE[L][-1] + 1, "sheet sets": n,
                                "draws per column, per quire": sum(draws("binding", L, QUIRE[L][-1] + 1, 138)),
                                "draws per column, per sheet": sum(d), "r per sheet": sum(d) / (n - 1) / 138}
        say("", "Design: " + json.dumps(res["design"]))
        if sys.argv[7:] == ["controls"]: stop("controls-only")

        pool = multiprocessing.get_context("fork").Pool(2)
        for j, x in pool.imap_unordered(write, JOBS, 1):
            res["runs"]["|".join(map(str, j))] = x; dump(); print("wrote", j, x, flush=True)
        pool.close(); pool.join()
        run = lambda j: res["runs"]["|".join(map(str, j))]
        say("", "4. Tables and reader:", "",
            "| Arm | Section | Seed | Recovered | Shared | Edges changed | Table sets | Draws | Stuck | Entries changed, last set |",
            "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
            *(f"| {a} | {L} | {s} | " + ("undecodable | - | - | - | - | - | - |" if "undecodable" in (x := run((a, L, s))) else
              f"{x['recovered']:.2%} | {x['shared']} | {x['edges_changed']} | {x['sets']} | {x['tried']} | {x['stuck']} | {x['codes_changed']} |")
              for a, L, s in JOBS))
        bad = [j for j in JOBS if j[0] == "sheet" and ("undecodable" in run(j) or run(j)["recovered"] < .99 or run(j)["shared"] or run(j)["edges_changed"])]
        say("", f"Controls pass on the verdict texts: {not bad}")
        if bad: stop("control-failed")

    for L in "AB":
        B.VOY[L] = {"words": SC.words(SC.structure(L))}
        slot, m = B.SLOT.score(B.VOY[L]["words"]), B.R.measure(U.V[L])
        B.VOY[L].update(t448=m["t448"], near=m["near"], split=C.joins(SC.words(U.V[L]))[1], gates=C.D9.gate_measures(B.N.flat(U.V[L])),
                        tok_R=slot["tok_R"], typ_R=slot["typ_R"])
    res["voynich"] = {L: {k: v for k, v in x.items() if k != "words"} for L, x in B.VOY.items()}

    t535 = json.loads((RES / "t535/t535.json").read_text())["runs"]
    pool = multiprocessing.get_context("fork").Pool(2)  # forked here so the workers hold VOY
    for j, x in pool.imap_unordered(score, [j for j in JOBS if "undecodable" not in run(j)], 1):
        run(j).update(x); dump()
        print("scored", j, len(x["misses"]), x["misses"], round(x["gates"]["edge"], 3), flush=True)
    for L in "BA":
        for s in OLD_SEEDS: res["runs"][f"t535|{L}|{s}"] = t535[f"full|{L}|{s}"]
    for arm, seeds in (("t535", OLD_SEEDS), ("sheet", SEEDS), ("stack", SEEDS)):
        for s in seeds:
            path = {L: RES / "t535" / f"{L}_seed{s}" if arm == "t535" else stem((arm, L, s)) for L in "AB"}
            if not all(Path(f"{p}.lines.jsonl").exists() for p in path.values()): continue
            x = res["books"][f"{arm}|{s}"] = sheet_stats({L: read(p) for L, p in path.items()}); dump()
            print("book", arm, s, f"partner {x['partner']:+.2f} slope {x['slope']:+.3f}", flush=True)

    books = [res["books"][f"sheet|{s}"] for s in SEEDS]
    rule = res["rule"] = {
        "partner inside, seeds": sum(VCI[0] <= x["partner"] <= VCI[1] for x in books),
        "slope below nesting, seeds": sum(x["slope"] < NEST_MIN for x in books),
        "drift matches": {L: sum("drift" not in run(("sheet", L, s))["misses"] for s in SEEDS) for L in "AB"},
        "median misses": {L: statistics.median(len(run(("sheet", L, s))["misses"]) for s in SEEDS) for L in "BA"}}
    partner, drift = rule["partner inside, seeds"] >= 3, min(rule["drift matches"].values()) >= 3
    rest = rule["slope below nesting, seeds"] == 5 and all(rule["median misses"][L] <= OLD_MISSES[L] for L in "AB")
    stop("refuted" if not (partner and drift) else "favored" if rest else "undecided")
