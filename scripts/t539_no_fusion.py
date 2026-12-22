"""T539: T535's scribe with f 0, no fitting. Plan: results/t539/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t539_no_fusion.py REPO BIBLES WORK DL OUTDIR SLOTDL"""
import json, multiprocessing, os, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t535_combined_edge as T  # noqa: E402

C, K, M, N, U, R, SC, S22, SLOT = T.C, T.K, T.M, T.N, T.U, T.R, T.SC, T.S22, T.SLOT
CELL = T.CELL | {"f": 0}
SEEDS = range(630, 635)
JOBS = [(L, s) for L in "BA" for s in SEEDS]
md = []


def generate(L, seed, cell):
    K.EDGE = True; M.DESKS.clear()
    return C.gen(L, cell["h"], cell["r"], cell["f"], seed)


def write(job):
    L, seed = job
    try: X, truth = generate(L, seed, CELL)
    except RuntimeError as e: return job, None, {"undecodable": str(e)}
    ds, count = M.desks("revise", L, CELL["r"], seed)
    (OUT / f"{L}_seed{seed}.lines.jsonl").write_text(C.F.dump(X)); (OUT / f"{L}_seed{seed}.layout.json").write_text(S22.layout(X))
    return job, X, {"recovered": M.recover(X, truth, L, ds), "shared": S22.shared(ds), "habit": C.H.COUNT["habit"],
                    "edges_changed": sum(K.ends(s) != K.ends(M.BASE[c]) for d in ds for c, s in d.G.items()),
                    "codes_changed": sum(s != M.BASE[c] for c, s in ds[-1].G.items()), **count}


def score(item):
    job, X = item
    x = T.measure(X, job[0])
    x["misses"] = T.T448.misses(x["t448"], T.VOY[job[0]]["t448"])
    return job, x


def say(*lines):
    md.extend(lines); (OUT / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(lines), flush=True)


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    C.setup(); K.T8.edits = K.edits
    OUT = U.OUT; OUT.mkdir(parents=True, exist_ok=True); RES = HERE.parent / "results"
    res = {"cell": CELL, "runs": {}}

    def dump(): (OUT / "t539.json").write_text(json.dumps(res, indent=1) + "\n")

    def stop(verdict):
        res["verdict"] = verdict; dump(); print("verdict:", verdict, flush=True); sys.exit()

    say("## T539 controls", "", "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.", "")
    X = generate("B", 610, T.CELL)[0]
    same = [C.F.dump(X) == (RES / "t535/B_seed610.lines.jsonl").read_text(), S22.layout(X) == (RES / "t535/B_seed610.layout.json").read_text()]
    res["reproduced"] = same
    say(f"1. f .08 against T535 B seed 610: lines {'byte-identical' if same[0] else 'DIFFER'}, "
        f"layout {'byte-identical' if same[1] else 'DIFFERS'}.")
    res["slot_controls"] = SLOT.controls()
    say("2. T518 classifier controls:", *(f"   - {x.strip()}" for x in SLOT.md[-3:]))
    if not (all(same) and res["slot_controls"]): stop("control-failed")

    for L in "AB":
        T.VOY[L] = {"words": SC.words(SC.structure(L))}
        slot = SLOT.score(T.VOY[L]["words"])
        m = R.measure(U.V[L])
        T.VOY[L].update(t448=m["t448"], near=m["near"], split=C.joins(SC.words(U.V[L]))[1], gates=C.D9.gate_measures(N.flat(U.V[L])),
                        tok_R=slot["tok_R"], typ_R=slot["typ_R"])
    res["voynich"] = {L: {k: v for k, v in x.items() if k != "words"} for L, x in T.VOY.items()}
    pool = multiprocessing.get_context("fork").Pool(2)  # forked after VOY is set
    texts = {}
    for j, X, x in pool.imap_unordered(write, JOBS, 1):
        texts[j] = X; res["runs"]["|".join(map(str, j))] = x; dump(); print("wrote", j, x, flush=True)
    run = lambda j: res["runs"]["|".join(map(str, j))]
    say("", "3 and 4. Tables and reader:", "",
        "| Section | Seed | Recovered | Shared | Entries with an edge changed | Entries changed, last quire | Draws | Stuck |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
        *(f"| {L} | {s} | " + ("undecodable | - | - | - | - | - |" if "undecodable" in (x := run((L, s))) else
          f"{x['recovered']:.2%} | {x['shared']} | {x['edges_changed']} | {x['codes_changed']} | {x.get('tried', 0)} | {x.get('stuck', 0)} |")
          for L, s in JOBS))
    bad = [j for j in JOBS if "undecodable" in run(j) or run(j)["recovered"] < .99 or run(j)["shared"] or run(j)["edges_changed"]]
    say("", f"Controls pass on the verdict texts: {not bad}")
    if bad: stop("control-failed")

    for j, x in pool.imap_unordered(score, [(j, texts[j]) for j in JOBS], 1):
        run(j).update(x); dump()
        print("scored", j, len(x["misses"]), x["misses"], flush=True)

    miss = {L: statistics.median(len(run((L, s))["misses"]) for s in SEEDS) for L in "BA"}
    typed = sum("types" not in run(("B", s))["misses"] for s in SEEDS)
    res["median_misses"], res["types_in_band_B"] = miss, typed
    stop("favored" if miss["B"] <= 1 and miss["A"] <= 2 and typed >= 4 else "refuted" if miss["B"] >= 3 else "undecided")
