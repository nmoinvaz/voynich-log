"""T533: T530's edge-keeping quire revisions with T525's nearest-card habit. Plan: results/t533/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t533_edge_card.py REPO BIBLES WORK DL OUTDIR SLOTDL"""
import json, multiprocessing, os, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t525_table_nearest as C  # noqa: E402
import t530_edge_revisions as E  # noqa: E402
import t518_slot_target as S8  # noqa: E402

P, M, T8 = C.P, E.M, E.T8
R_REV, H_GRID, FIT, SEEDS = .05, (.25, .33, .4), range(480, 483), range(600, 605)
_USE = M.Desk.use


def use(desk):
    """Desk.use, with the habit's list of spellings kept per quire."""
    _USE(desk)
    if not hasattr(desk, "habit_cands"): desk.habit_cands = {}
    P.CANDS = desk.habit_cands


def text(L, h, r, seed):
    C.MODE["reading"] = "card"; C.COUNT.clear()
    P.HABIT.update(h=h, seed=seed)
    return M.text("revise", L, r, seed)


def made(L, h, r, seed):
    """A text, its layout string and what the reader and the table checks say of it."""
    T, truth = text(L, h, r, seed)
    n, stuck = C.COUNT["habit"], C.COUNT["no choice"]
    ds, count = M.desks("revise", L, r, seed)
    return T, {"recovered": M.recover(T, truth, L, ds), "shared": E.P.shared(ds),
               "edges_changed": sum(E.ends(s) != E.ends(M.BASE[c]) for d in ds for c, s in d.G.items()),
               "codes_changed": sum(s != M.BASE[c] for c, s in ds[-1].G.items()),
               "habit": n, "no choice": stuck, "stuck": count.get("stuck", 0), "tried": count.get("tried", 0)}


def measure(T):
    m = M.R.measure(T)
    return {"t448": m["t448"], "near": m["near"], "split": m["split"], "gates": M.D9.gate_measures(M.N.flat(T))}


def fit_job(job):
    L, h, seed = job
    T, x = made(L, h, R_REV, seed)
    x.update(measure(T))
    x["misses"] = M.T448.misses(x["t448"], V[L]["t448"])
    return job, x


def write_job(job):
    L, h, seed = job
    T, x = made(L, h, R_REV, seed)
    (OUT / f"{L}_seed{seed}.lines.jsonl").write_text(M.F.dump(T))
    (OUT / f"{L}_seed{seed}.layout.json").write_text(E.P.layout(T))
    return job, x


def score_job(job):
    L, h, seed = job
    lines = [ln for ln in S8.lines_of((OUT / f"{L}_seed{seed}.lines.jsonl").read_text())]
    T = text(L, h, R_REV, seed)[0]
    assert M.F.dump(T) == (OUT / f"{L}_seed{seed}.lines.jsonl").read_text()
    x = measure(T)
    x["misses"] = M.T448.misses(x["t448"], V[L]["t448"])
    x["slot"] = S8.score(S8.words_of(lines)[:len(VOY[L])])
    return job, x


def key(job): return "|".join(map(str, job))


V, VOY = {}, {}

if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    M.R.setup(); C.hook(); M.F.place = P.place; M.Desk.use = use
    OUT = M.U.OUT; OUT.mkdir(parents=True, exist_ok=True); RES = OUT.parent; M.OUT = OUT
    M.N.glyphs = M.glyphs; M.BASE.update(M.N.G)
    for role in M.ROLES:
        M.GRAMMAR[role] = set().union(*(T8.pairs(M.glyphs(s)) for c, s in M.BASE.items() if M.column(c) == role))
    for L in "AB": M.QUIRES[L] = M.quires(L)
    M.STRICT, T8.edits, E.EDGE = True, E.edits, True
    res = {}
    md = ["## T533 controls", "", "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used."]

    def say(*lines):
        md.extend(lines); (OUT / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(lines), flush=True)

    def save(): (OUT / "t533.json").write_text(json.dumps(res, indent=1) + "\n")

    def stop(verdict):
        res["verdict"] = verdict; save(); print("verdict:", verdict); sys.exit()

    ok = True
    res["reproduced"] = {}
    say("", "### 1 and 2. Earlier texts reproduced", "", "| Setting | Against | Lines | Layout | Reader |", "|---|---|---|---|---:|")
    for h, r, seed, old in ((0, R_REV, 590, "t530/B_seed590"), (.5, 0, 560, "t525/card_B_seed560")):
        M.DESKS.clear()
        T, x = made("B", h, r, seed)
        same = [M.F.dump(T) == (RES / f"{old}.lines.jsonl").read_text(), E.P.layout(T) == (RES / f"{old}.layout.json").read_text()]
        ok &= all(same); res["reproduced"][old] = {"same": same, **x}
        say(f"| h {h}, r {r} | {old} | " + " | ".join("byte-identical" if s else "DIFFERS" for s in same) + f" | {x['recovered']:.2%} |")
    if not ok: stop("control-failed")

    say("", "### T518's own controls", "")
    res["slot_controls"] = S8.controls()
    say(*S8.md[1:])

    V.update({L: measure(M.U.V[L]) for L in "AB"})
    VOY.update({L: list(S8.SC.words(S8.SC.structure(L))) for L in "AB"})
    for L in "AB": V[L]["slot"] = S8.score(VOY[L])
    res["voynich"] = V

    pool = multiprocessing.get_context("fork").Pool(2)

    def jobs(f, js, tag):
        out = {}
        for j, x in pool.imap_unordered(f, js, 1):
            out[j] = x
            res.setdefault(tag, {}).setdefault(key(j), {}).update(x); save()
            print(tag, j, {k: x[k] for k in ("recovered", "near", "misses", "shared", "edges_changed") if k in x}, file=sys.stderr, flush=True)
        return out

    fit = jobs(fit_job, [("B", h, i) for h in H_GRID for i in FIT], "fit")
    med = lambda h: statistics.median(fit["B", h, i]["near"] for i in FIT)
    elig = [h for h in H_GRID if all(fit["B", h, i]["recovered"] >= .99 for i in FIT)]
    res["eligible"] = elig
    say("", "### Fit on B, seeds 480-482", "", "| h | Near-repeat excess, median | Reader, lowest | T448 missed, median |", "|---:|---:|---:|---:|",
        *(f"| {h} | {med(h):+.1%} | {min(fit['B', h, i]['recovered'] for i in FIT):.2%} | "
          f"{statistics.median(len(fit['B', h, i]['misses']) for i in FIT):g} |" for h in H_GRID))
    if not elig: stop("control-failed")
    best = res["chosen"] = min(elig, key=lambda h: (abs(med(h) - V["B"]["near"]), h))
    say("", f"Eligible h: {elig}. Chosen: {best} (Voynich B {V['B']['near']:+.1%}).")

    js = [(L, best, i) for L in "BA" for i in SEEDS]
    wr = jobs(write_job, js, "verdict_runs")
    say("", f"### 3. Verdict seeds, h = {best}: reader and tables", "",
        "| Section | Seed | Recovered | Shared spellings | Entries with an edge changed | Entries changed, last quire | Habit occasions | No choice |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
        *(f"| {L} | {i} | {(x := wr[L, best, i])['recovered']:.2%} | {x['shared']} | {x['edges_changed']} | {x['codes_changed']} | "
          f"{x['habit']:,} | {x['no choice'] / x['habit']:.1%} |" for L, _, i in js))
    bad = [j for j in js if wr[j]["recovered"] < .99 or wr[j]["shared"] or wr[j]["edges_changed"]]
    say("", f"All pass: {not bad}")
    if bad: stop("control-failed")

    sc = jobs(score_job, js, "verdict_runs")
    misses = {L: statistics.median(len(sc[L, best, i]["misses"]) for i in SEEDS) for L in "BA"}
    res["median_misses"] = misses
    stop("favored" if misses["B"] <= 2 and misses["A"] <= 4 else "refuted" if misses["B"] >= 5 else "undecided")
