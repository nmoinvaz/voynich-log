"""T531: one cipher scribe with s 2, strict quire revisions, the card habit h and fusion f. Plan: results/t531/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t531_combined.py REPO BIBLES WORK DL OUTDIR SLOTDL"""
import json, multiprocessing, os, random, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t512_revised_tables as M  # noqa: E402
import t522_strict_tables as S22  # noqa: E402
import t525_table_nearest as H  # noqa: E402
import t518_slot_target as SLOT  # noqa: E402
from t252_joins import joins  # noqa: E402

P, R, D9 = H.P, M.R, M.D9
F, U, N, T448, SC = M.F, M.U, M.N, M.T448, M.SC
R_STRICT = .05
F_GRID, H_GRID, FIT, SEEDS = (.06, .08, .10, .12), (.25, .33, .4), range(480, 483), range(580, 585)
VOY, md = {}, []


def setup():
    R.setup()
    N.glyphs = M.glyphs; M.BASE.update(N.G)
    for role in M.ROLES:
        M.GRAMMAR[role] = set().union(*(M.T8.pairs(M.glyphs(s)) for c, s in M.BASE.items() if M.column(c) == role))
    for L in "AB": M.QUIRES[L] = M.quires(L)
    M.STRICT, M.DECK = True, {"A": 2, "B": 2}
    H.MODE["reading"] = "card"; H.hook(); F.place = P.place
    use = M.Desk.use

    def use_desk(d):
        use(d)
        if not hasattr(d, "spell"): d.spell = {}
        P.CANDS = d.spell  # allowed spellings belong to the tables on the desk

    M.Desk.use = use_desk


def gen(L, h, r, f, seed):
    M.FRAC = f; P.HABIT.update(h=h, seed=seed); H.COUNT.clear()
    return M.text("revise", L, r, seed)


def write(T, name):
    (OUT / f"{name}.lines.jsonl").write_text(F.dump(T)); (OUT / f"{name}.layout.json").write_text(S22.layout(T))


def run(job):
    L, h, f, seed, keep = job
    try: T, truth = gen(L, h, R_STRICT, f, seed)
    except RuntimeError as e: return job, {"undecodable": str(e)}
    habit = H.COUNT["habit"]
    ds = M.desks("revise", L, R_STRICT, seed)[0]
    if keep: write(T, f"{L}_seed{seed}")
    rec = M.recover(T, truth, L, ds)
    m = R.measure(T)
    slot = SLOT.score(SC.words(T)[:len(VOY[L]["words"])])
    return job, {"recovered": rec, "t448": m["t448"], "misses": T448.misses(m["t448"], VOY[L]["t448"]), "near": m["near"],
                 "split": m["split"], "gates": D9.gate_measures(N.flat(T)), "tok_R": slot["tok_R"], "typ_R": slot["typ_R"],
                 "readable": slot["readable"], "shared": S22.shared(ds), "habit": habit}


def say(*lines):
    md.extend(lines); (OUT / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(lines), flush=True)


def controls():
    res, ok = {}, True
    say("## T531 controls", "", "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.", "",
        "| Control | Result | Pass |", "|---|---|---|")
    parents = (("h 0, r 0, f .06: T509 B seed 480", ("B", 0, 0, .06, 480), f"t509/{D9.NAME}_seed480"),
               ("r .05, h 0: T522 B seed 540", ("B", 0, R_STRICT, .06, 540), "t522/B_seed540"),
               ("h .5, r 0: T525 card B seed 560", ("B", .5, 0, .06, 560), "t525/card_B_seed560"),
               ("h 0, r 0, f .15: T524 A seed 550", ("A", 0, 0, .15, 550), "t524/A_seed550"))
    for label, args, path in parents:
        T = gen(*args)[0]
        same = [F.dump(T) == (RES / f"{path}.lines.jsonl").read_text(), S22.layout(T) == (RES / f"{path}.layout.json").read_text()]
        res[label] = same; ok &= all(same)
        say(f"| {label} | lines {'identical' if same[0] else 'DIFFER'}, layout {'identical' if same[1] else 'DIFFERS'} | {'yes' if all(same) else 'NO'} |")
    near = SC.near(P.plant(gen("B", 0, 0, .06, 480)[0], random.Random("plant 480")), random.Random(1))
    res["planted"] = near; ok &= near > 0
    say(f"| Planted near-repeats (rate .2) | excess {near:+.1%} | {'yes' if near > 0 else 'NO'} |")
    slot = SLOT.controls(); ok &= slot; res["slot"] = slot
    say(f"| T518 classifier controls | {'; '.join(x.strip() for x in SLOT.md[-3:])} | {'yes' if slot else 'NO'} |")
    return ok, res


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    setup()
    OUT = U.OUT; OUT.mkdir(parents=True, exist_ok=True); RES = HERE.parent / "results"
    res = {"fit": {}, "verdict_runs": {}}

    def dump(): (OUT / "t531.json").write_text(json.dumps(res, indent=1) + "\n")

    def stop(verdict):
        res["verdict"] = verdict; dump(); print("verdict:", verdict, flush=True); sys.exit()

    ok, res["controls"] = controls()
    if not ok: stop("control-failed")
    for L in "AB":
        m = R.measure(U.V[L]); ws = SC.words(SC.structure(L)); slot = SLOT.score(ws)
        VOY[L] = {"words": ws, "t448": m["t448"], "near": m["near"], "split": joins(SC.words(U.V[L]))[1],
                  "gates": D9.gate_measures(N.flat(U.V[L])), "tok_R": slot["tok_R"], "typ_R": slot["typ_R"]}
    res["voynich"] = {L: {k: v for k, v in x.items() if k != "words"} for L, x in VOY.items()}
    pool = multiprocessing.get_context("fork").Pool(2)

    def jobs(js, tag):
        out = {}
        for j, x in pool.imap_unordered(run, js, 1):
            out[j] = x; res[tag]["|".join(map(str, j[:4]))] = x; dump()
            print(tag, j, x.get("undecodable") or (round(x["recovered"], 4), round(x["near"], 3), len(x["misses"]), x["misses"]), flush=True)
        return out

    fit = jobs([("B", h, f, i, False) for f in F_GRID for h in H_GRID for i in FIT], "fit")
    cells = {}
    for f in F_GRID:
        for h in H_GRID:
            xs = [fit["B", h, f, i, False] for i in FIT]
            if any("undecodable" in x for x in xs): cells[f, h] = {"eligible": False}; continue
            cells[f, h] = {"low": min(x["recovered"] for x in xs), "misses": statistics.median(len(x["misses"]) for x in xs),
                           "near": statistics.median(x["near"] for x in xs)}
            cells[f, h]["eligible"] = cells[f, h]["low"] >= .99
    res["cells"] = {f"{f}|{h}": c for (f, h), c in cells.items()}
    elig = [k for k, c in cells.items() if c["eligible"]]
    if not elig: stop("control-failed")
    f, h = min(elig, key=lambda k: (cells[k]["misses"], abs(cells[k]["near"] - VOY["B"]["near"]), k))
    res["chosen"] = {"f": f, "h": h}; dump()
    print("chosen f", f, "h", h, flush=True)

    ver = jobs([(L, h, f, i, True) for L in "BA" for i in SEEDS], "verdict_runs")
    say("", "Reader and spellings shared between letters on any table, verdict texts:", "",
        "| Layout | Seed | Recovered | Shared |", "|---|---:|---:|---:|")
    rows = {(L, i): ver[L, h, f, i, True] for L in "BA" for i in SEEDS}
    say(*(f"| {L} | {i} | " + ("undecodable | - |" if "undecodable" in x else f"{x['recovered']:.2%} | {x['shared']} |") for (L, i), x in rows.items()))
    if any("undecodable" in x or x["recovered"] < .99 for x in rows.values()): stop("control-failed")
    miss = {L: statistics.median(len(rows[L, i]["misses"]) for i in SEEDS) for L in "BA"}
    res["median_misses"] = miss
    stop("favored" if miss["B"] <= 2 and miss["A"] <= 3 else "refuted" if miss["B"] >= 5 else "undecided")
