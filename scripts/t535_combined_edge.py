"""T535: T531's cipher scribe with T530's edge-keeping revisions, no fitting. Plan: results/t535/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t535_combined_edge.py REPO BIBLES WORK DL OUTDIR SLOTDL"""
import json, multiprocessing, os, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t531_combined as C  # noqa: E402
import t530_edge_revisions as K  # noqa: E402

M, N, U, R, SC, S22, SLOT, T448 = C.M, C.N, C.U, C.R, C.SC, C.S22, C.SLOT, C.T448
CELL = {"h": .4, "r": C.R_STRICT, "f": .08}
SEEDS, ABL_SEEDS = range(610, 615), range(610, 613)
VERDICT = [("full", L, s) for L in "BA" for s in SEEDS]
ABLATION = [(f"{k}0", "B", s) for k in "hrf" for s in ABL_SEEDS]
VOY, md = {}, []


def generate(job, edge=True):
    arm, L, seed = job
    cell = dict(CELL)
    if arm != "full": cell[arm[0]] = 0
    K.EDGE = edge; M.DESKS.clear()  # tables made under the other rule must not be reused
    return C.gen(L, cell["h"], cell["r"], cell["f"], seed), cell


def path(job):
    arm, L, seed = job
    return (OUT if arm == "full" else OUT / "ablation") / (f"{L}_seed{seed}" if arm == "full" else f"{arm}_{L}_seed{seed}")


def write(job):
    try: (T, truth), cell = generate(job)
    except RuntimeError as e: return job, {"undecodable": str(e)}
    ds, count = M.desks("revise", job[1], cell["r"], job[2])
    p = path(job)
    Path(f"{p}.lines.jsonl").write_text(C.F.dump(T)); Path(f"{p}.layout.json").write_text(S22.layout(T))
    return job, {"recovered": M.recover(T, truth, job[1], ds), "shared": S22.shared(ds), "habit": C.H.COUNT["habit"],
                 "edges_changed": sum(K.ends(s) != K.ends(M.BASE[c]) for d in ds for c, s in d.G.items()),
                 "codes_changed": sum(s != M.BASE[c] for c, s in ds[-1].G.items()), **count}


def measure(T, L):
    m = R.measure(T)
    slot = SLOT.score(SC.words(T)[:len(VOY[L]["words"])])
    return {"t448": m["t448"], "near": m["near"], "split": m["split"], "gates": C.D9.gate_measures(N.flat(T)),
            "tok_R": slot["tok_R"], "typ_R": slot["typ_R"], "readable": slot["readable"]}


def score(job):
    (T, _), _ = generate(job)
    assert C.F.dump(T) == Path(f"{path(job)}.lines.jsonl").read_text()
    x = measure(T, job[1])
    x["misses"] = T448.misses(x["t448"], VOY[job[1]]["t448"])
    return job, x


def say(*lines):
    md.extend(lines); (OUT / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(lines), flush=True)


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    C.setup(); K.T8.edits = K.edits
    OUT = U.OUT; (OUT / "ablation").mkdir(parents=True, exist_ok=True); RES = HERE.parent / "results"
    res = {"cell": CELL, "runs": {}}

    def dump(): (OUT / "t535.json").write_text(json.dumps(res, indent=1) + "\n")

    def stop(verdict):
        res["verdict"] = verdict; dump(); print("verdict:", verdict, flush=True); sys.exit()

    say("## T535 controls", "", "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.", "")
    T = generate(("full", "B", 580), edge=False)[0][0]
    same = [C.F.dump(T) == (RES / "t531/B_seed580.lines.jsonl").read_text(), S22.layout(T) == (RES / "t531/B_seed580.layout.json").read_text()]
    res["reproduced"] = same
    say(f"1. Edge-keeping off against T531 B seed 580: lines {'byte-identical' if same[0] else 'DIFFER'}, "
        f"layout {'byte-identical' if same[1] else 'DIFFERS'}.")
    res["slot_controls"] = SLOT.controls()
    say("2. T518 classifier controls:", *(f"   - {x.strip()}" for x in SLOT.md[-3:]))
    if not (all(same) and res["slot_controls"]): stop("control-failed")

    pool = multiprocessing.get_context("fork").Pool(2)
    for j, x in pool.imap_unordered(write, VERDICT + ABLATION, 1):
        res["runs"]["|".join(map(str, j))] = x; dump(); print("wrote", j, x, flush=True)
    run = lambda j: res["runs"]["|".join(map(str, j))]
    say("", "3 and 4. Tables and reader:", "",
        "| Arm | Section | Seed | Recovered | Shared | Entries with an edge changed | Entries changed, last quire | Draws | Stuck |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|",
        *(f"| {a} | {L} | {s} | " + ("undecodable | - | - | - | - | - |" if "undecodable" in (x := run((a, L, s))) else
          f"{x['recovered']:.2%} | {x['shared']} | {x['edges_changed']} | {x['codes_changed']} | {x.get('tried', 0)} | {x.get('stuck', 0)} |")
          for a, L, s in VERDICT + ABLATION))
    bad = [j for j in VERDICT if "undecodable" in run(j) or run(j)["recovered"] < .99 or run(j)["shared"] or run(j)["edges_changed"]]
    say("", f"Controls pass on the verdict texts: {not bad}")
    if bad: stop("control-failed")

    for L in "AB":
        VOY[L] = {"words": SC.words(SC.structure(L))}
        slot = SLOT.score(VOY[L]["words"])
        m = R.measure(U.V[L])
        VOY[L].update(t448=m["t448"], near=m["near"], split=C.joins(SC.words(U.V[L]))[1], gates=C.D9.gate_measures(N.flat(U.V[L])),
                      tok_R=slot["tok_R"], typ_R=slot["typ_R"])
    res["voynich"] = {L: {k: v for k, v in x.items() if k != "words"} for L, x in VOY.items()}
    pool.close(); pool.join()
    pool = multiprocessing.get_context("fork").Pool(2)  # fork again so the workers hold VOY
    for j, x in pool.imap_unordered(score, [j for j in VERDICT + ABLATION if "undecodable" not in run(j)], 1):
        run(j).update(x); dump()
        print("scored", j, len(x["misses"]), x["misses"], round(x["gates"]["edge"], 3), flush=True)

    miss = {L: statistics.median(len(run(("full", L, s))["misses"]) for s in SEEDS) for L in "BA"}
    res["median_misses"] = miss
    stop("favored" if miss["B"] <= 2 and miss["A"] <= 3 else "refuted" if miss["B"] >= 5 else "undecided")
