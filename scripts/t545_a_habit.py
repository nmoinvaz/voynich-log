"""T545: T533's scribe with a weaker nearest-card habit for Currier A. Plan: results/t545/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t545_a_habit.py REPO BIBLES WORK DL OUTDIR SLOTDL"""
import json, multiprocessing, os, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t543_own_model as O  # noqa: E402

Q, M, K, E, C, P, T8 = O.Q, O.M, O.K, O.E, O.C, O.P, O.Q.T8
NAMES, H_GRID, FIT, SEEDS, L = ("bible", "italian"), (.1, .2, .3), range(480, 483), range(670, 675), "A"
LABEL = {"bible": "Latin Bible", "italian": "Italian Bible"}


def stem(name, h, seed): return OUT / f"{name}_A_h{round(h * 100)}_seed{seed}"


def read_job(job):
    name, h, seed = job
    O.use_text(name)
    T, x = K.made(L, h, Q.REV, seed)
    Path(f"{stem(*job)}.lines.jsonl").write_text(M.F.dump(T))
    Path(f"{stem(*job)}.layout.json").write_text(E.P.layout(T))
    return job, x


def score_job(job):
    name, h, seed = job
    O.use_text(name)
    T = K.text(L, h, Q.REV, seed)[0]
    assert M.F.dump(T) == Path(f"{stem(*job)}.lines.jsonl").read_text()
    x = K.measure(T)
    x["misses"] = M.T448.misses(x["t448"], V["t448"])
    return job, x


def key(job): return "|".join(map(str, job))


V = {}

if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    M.R.setup(); C.hook(); M.F.place = P.place; M.Desk.use = K.use
    OUT = M.U.OUT; OUT.mkdir(parents=True, exist_ok=True); RES = OUT.parent; M.OUT = OUT
    M.N.glyphs = M.glyphs; M.BASE.update(M.N.G)
    for role in M.ROLES:
        M.GRAMMAR[role] = set().union(*(T8.pairs(M.glyphs(s)) for c, s in M.BASE.items() if M.column(c) == role))
    for x in "AB": M.QUIRES[x] = M.quires(x)
    M.STRICT, T8.edits, E.EDGE = True, E.edits, True
    res = {}
    md = ["## T545 controls", ""]

    def say(*lines):
        md.extend(lines); (OUT / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(lines), flush=True)

    def save(): (OUT / "t545.json").write_text(json.dumps(res, indent=1) + "\n")

    def stop(verdict):
        res["verdict"] = verdict; save(); print("verdict:", verdict); sys.exit()

    italian = Q.vx.bible("Italian")
    Q.TEXTS.update({n: Q.units(Q.cipher_letters(w)[:Q.LETTERS]) for n, w in (("bible", Q.vx.bible("Latin")), ("italian", italian))})
    assert Q.TEXTS["bible"] == M.U.UNITS["Latin"]
    Q.MODELS.update(Latin=(M.F.TRI, M.F.BI, M.F.ALPHA, M.R.QUAD, M.R.CTX3), Italian=Q.model(italian[20000:]))

    say("### 1. T533's Latin Bible A seed 600 (h .4) reproduced", "", "| Lines | Layout | Reader |", "|---|---|---:|")
    O.use_text("bible")
    T, x = K.made(L, Q.H, Q.REV, 600)
    old = RES / "t533" / "A_seed600"
    same = [M.F.dump(T) == Path(f"{old}.lines.jsonl").read_text(), E.P.layout(T) == Path(f"{old}.layout.json").read_text()]
    res["reproduced"] = same
    say("| " + " | ".join("byte-identical" if s else "DIFFERS" for s in same) + f" | {x['recovered']:.2%} |")
    if not all(same): stop("control-failed")

    V.update(K.measure(M.U.V[L])); res["voynich"] = V
    pool = multiprocessing.get_context("fork").Pool(2)  # after V, so the workers hold it

    def jobs(f, js):
        for j, x in pool.imap_unordered(f, js, 1):
            res.setdefault("runs", {}).setdefault(key(j), {}).update(x); save()
            print(f.__name__, j, {k: x[k] for k in ("recovered", "near", "misses", "shared", "edges_changed") if k in x}, file=sys.stderr, flush=True)

    def table(title, js):
        R = res["runs"]
        say("", title, "", "| Plaintext | h | Seed | Recovered | Shared spellings | Entries with an edge changed |", "|---|---:|---:|---:|---:|---:|",
            *(f"| {LABEL[n]} | {h} | {i} | {(x := R[key((n, h, i))])['recovered']:.2%} | {x['shared']} | {x['edges_changed']} |" for n, h, i in js))
        return [j for j in js if R[key(j)]["recovered"] < .99 or R[key(j)]["shared"] or R[key(j)]["edges_changed"]]

    fit = [("bible", h, i) for h in H_GRID for i in FIT]
    jobs(read_job, fit)
    bad = table("### 2. Reader and tables, fit texts", fit)
    elig = res["eligible"] = [h for h in H_GRID if not any(j[1] == h for j in bad)]
    if not elig: stop("control-failed")
    jobs(score_job, [j for j in fit if j[1] in elig])
    R = res["runs"]
    med = {h: statistics.median(R[key(("bible", h, i))]["near"] for i in FIT) for h in elig}
    res["fit_median_near"] = med
    best = res["chosen"] = min(elig, key=lambda h: (abs(med[h] - V["near"]), h))
    res["within_50"] = [h for h in elig if abs(med[h] - V["near"]) <= .5 * V["near"]]
    print("fit", med, "chosen", best, "within 50%", res["within_50"], flush=True)

    js = [(n, best, i) for n in NAMES for i in SEEDS]
    jobs(read_job, js)
    bad = table("### 3. Reader and tables, verdict texts", js)
    say("", f"Verdict texts failing: {bad or 'none'}")
    if bad: stop("control-failed")
    jobs(score_job, js)

    res["median_misses"] = {n: statistics.median(len(R[key((n, best, i))]["misses"]) for i in SEEDS) for n in NAMES}
    res["near_in_band"] = {n: sum("near" not in R[key((n, best, i))]["misses"] for i in SEEDS) for n in NAMES}
    if not res["within_50"]: stop("refuted")
    stop("favored" if all(res["median_misses"][n] <= 1 and res["near_in_band"][n] >= 4 for n in NAMES) else "undecided")
