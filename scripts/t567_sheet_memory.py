"""T567: T535's scribe writing sheet by sheet, his card habit looking over the whole open sheet. Plan: results/t567/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t567_sheet_memory.py REPO BIBLES WORK DL OUTDIR SLOTDL"""
import collections, json, multiprocessing, os, statistics, sys, types
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t554_sheet_revisions as V  # noqa: E402

B, C, M, U, S22, SC, T448 = V.B, V.C, V.M, V.U, V.S22, V.SC, V.T448
P = C.H.P  # t521, whose place() asks for a fresh memory at each page
SEEDS = range(820, 825)
JOBS = [(L, s) for L in "BA" for s in SEEDS]
md = []


def generate(memory, arm, L, seed):
    """V.generate with the habit's memory set to the last five words of the page, or to the open sheet."""
    sheets = V.plan("sheet", L, seed)[1]  # sheet of each page, in stack order
    desks, page = {}, iter(range(len(sheets)))

    def deque(maxlen):
        i = next(page)
        if memory == "five": return collections.deque(maxlen=maxlen)
        return desks.setdefault(sheets[i], collections.deque())

    P.collections = types.SimpleNamespace(deque=deque)
    try: T, info = V.generate(arm, L, seed)
    finally: P.collections = collections
    assert next(page, None) is None
    if memory == "sheet":
        sizes = [len(d) for d in desks.values()]
        info.update(habit=C.H.COUNT["habit"], sheets=len(sizes), on_sheet_median=statistics.median(sizes), on_sheet_max=max(sizes))
    else:
        info["habit"] = C.H.COUNT["habit"]
    return T, info


def stem(L, seed): return OUT / f"{L}_seed{seed}"


def write(job):
    try: T, info = generate("sheet", "stack", *job)
    except RuntimeError as e: return job, {"undecodable": str(e)}
    Path(f"{stem(*job)}.lines.jsonl").write_text(C.F.dump(T)); Path(f"{stem(*job)}.layout.json").write_text(S22.layout(T))
    return job, info


def score(job):
    L, seed = job
    x = B.measure(V.read(stem(L, seed)), L)
    x["misses"] = T448.misses(x["t448"], B.VOY[L]["t448"])
    return job, x


def init(out):
    global OUT
    OUT = out


def say(*lines):
    md.extend(lines); (OUT / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(lines), flush=True)


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    V.setup()
    OUT = U.OUT; OUT.mkdir(parents=True, exist_ok=True); RES = HERE.parent / "results"
    res = {"runs": {}, "books": {}}

    def dump(): (OUT / "t567.json").write_text(json.dumps(res, indent=1) + "\n")

    def stop(verdict):
        res["verdict"] = verdict; dump(); print("verdict:", verdict, flush=True); sys.exit()

    say("## T567 controls", "", "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.", "")
    T, info = generate("five", "binding", "B", 610)
    same = [C.F.dump(T) == (RES / "t535/B_seed610.lines.jsonl").read_text(), S22.layout(T) == (RES / "t535/B_seed610.layout.json").read_text()]
    res["reproduced"] = same
    say(f"1. Memory of five words, binding order, against T535 B seed 610: lines {'byte-identical' if same[0] else 'DIFFER'}, "
        f"layout {'byte-identical' if same[1] else 'DIFFERS'} (reader {info['recovered']:.2%}).")
    v = V.sheet_stats({L: U.V[L] for L in "AB"}); res["voynich sheet"] = v
    m, lo, hi = v["boot"]
    ok = f"{m:+.2f}" == "-12.12"
    say(f"2. Voynich through T554's partner-excess code: {m:+.2f} (bootstrap {lo:+.2f} to {hi:+.2f}, {v['sheets']} sheets), "
        f"nesting slope {v['slope']:+.3f}: {'matches' if ok else 'DIFFERS'}.")
    if not (all(same) and ok): stop("control-failed")

    pool = multiprocessing.get_context("fork").Pool(2, init, (OUT,))
    for j, x in pool.imap_unordered(write, JOBS, 1):
        res["runs"]["|".join(map(str, j))] = x; dump(); print("wrote", j, x, flush=True)
    pool.close(); pool.join()
    run = lambda j: res["runs"]["|".join(map(str, j))]
    say("", "3. Tables and reader:", "",
        "| Section | Seed | Recovered | Shared | Edges changed | Sheets | Spellings on a sheet, median / max | Habit draws |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
        *(f"| {L} | {s} | " + ("undecodable | - | - | - | - | - |" if "undecodable" in (x := run((L, s))) else
          f"{x['recovered']:.2%} | {x['shared']} | {x['edges_changed']} | {x['sheets']} | {x['on_sheet_median']:g} / {x['on_sheet_max']} | {x['habit']} |")
          for L, s in JOBS))
    bad = [j for j in JOBS if "undecodable" in run(j) or run(j)["recovered"] < .99 or run(j)["shared"] or run(j)["edges_changed"]]
    say("", f"Controls pass on the verdict texts: {not bad}")
    if bad: stop("control-failed")

    for L in "AB":
        B.VOY[L] = {"words": SC.words(SC.structure(L))}
        slot, mv = B.SLOT.score(B.VOY[L]["words"]), B.R.measure(U.V[L])
        B.VOY[L].update(t448=mv["t448"], near=mv["near"], split=C.joins(SC.words(U.V[L]))[1], gates=C.D9.gate_measures(B.N.flat(U.V[L])),
                        tok_R=slot["tok_R"], typ_R=slot["typ_R"])
    res["voynich"] = {L: {k: v for k, v in x.items() if k != "words"} for L, x in B.VOY.items()}

    pool = multiprocessing.get_context("fork").Pool(2, init, (OUT,))  # forked here so the workers hold VOY
    for j, x in pool.imap_unordered(score, JOBS, 1):
        run(j).update(x); dump()
        print("scored", j, len(x["misses"]), x["misses"], round(x["gates"]["edge"], 3), flush=True)
    pool.close(); pool.join()
    for s in SEEDS:
        x = res["books"][str(s)] = V.sheet_stats({L: V.read(stem(L, s)) for L in "AB"}); dump()
        print("book", s, f"partner {x['partner']:+.2f} slope {x['slope']:+.3f}", flush=True)

    books = [res["books"][str(s)] for s in SEEDS]
    rule = res["rule"] = {
        "partner inside, seeds": sum(V.VCI[0] <= x["partner"] <= V.VCI[1] for x in books),
        "slope below nesting, seeds": sum(x["slope"] < V.NEST_MIN for x in books),
        "drift matches": {L: sum("drift" not in run((L, s))["misses"] for s in SEEDS) for L in "AB"},
        "median misses": {L: statistics.median(len(run((L, s))["misses"]) for s in SEEDS) for L in "BA"}}
    rest = (rule["slope below nesting, seeds"] == 5 and min(rule["drift matches"].values()) >= 3
            and all(rule["median misses"][L] <= V.OLD_MISSES[L] for L in "AB"))
    n = rule["partner inside, seeds"]
    stop("refuted" if n <= 1 else "favored" if n >= 3 and rest else "undecided")
