"""T551: T535's scribe on Currier A, fitting only A's nearest-card habit. Plan: results/t551/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t551_a_same_deck.py REPO BIBLES WORK DL OUTDIR SLOTDL"""
import json, multiprocessing, os, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t535_combined_edge as T535  # noqa: E402
import t533_edge_card as K533  # noqa: E402
import t543_own_model as O  # noqa: E402

C, E, M, S22, Q = T535.C, T535.K, T535.M, T535.S22, O.Q
L, R_REV, FUSE = "A", T535.CELL["r"], T535.CELL["f"]
NAMES, H_GRID, FIT, SEEDS = ("bible", "italian"), (.1, .2, .3, .4), range(480, 483), range(720, 725)
PLANT_H, PLANT_SEEDS = .25, range(880, 883)
LABEL = {"bible": "Latin Bible", "italian": "Italian Bible"}
V = {}


def stem(name, h, seed): return OUT / f"{name}_A_h{round(h * 100)}_seed{seed}"


def make(name, h, seed):
    O.use_text(name)
    E.EDGE = True; M.DESKS.clear()
    return C.gen(L, h, R_REV, FUSE, seed)


def read_job(job):
    name, h, seed = job
    try: T, truth = make(*job)
    except RuntimeError as e: return job, {"undecodable": str(e)}
    ds, count = M.desks("revise", L, R_REV, seed)
    Path(f"{stem(*job)}.lines.jsonl").write_text(C.F.dump(T))
    Path(f"{stem(*job)}.layout.json").write_text(S22.layout(T))
    return job, {"recovered": M.recover(T, truth, L, ds), "shared": S22.shared(ds),
                 "edges_changed": sum(E.ends(s) != E.ends(M.BASE[c]) for d in ds for c, s in d.G.items()),
                 "near": M.R.measure(T)["near"]}


def score_job(job):
    T = make(*job)[0]
    assert C.F.dump(T) == Path(f"{stem(*job)}.lines.jsonl").read_text()
    x = K533.measure(T)
    x["misses"] = M.T448.misses(x["t448"], V["t448"])
    return job, x


def hold(voynich): V.update(voynich)


def key(job): return "|".join(map(str, job))


def fit(runs, eligible, target):
    med = {h: statistics.median(runs[key(("bible", h, i))]["near"] for i in FIT) for h in eligible}
    return med, min(eligible, key=lambda h: (abs(med[h] - target), h))


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    C.setup(); E.T8.edits = E.edits
    OUT = M.U.OUT; OUT.mkdir(parents=True, exist_ok=True); RES = HERE.parent / "results"
    res, md = {"settings": {"s": M.DECK, "r": R_REV, "f": FUSE, "q": M.F.Q}, "runs": {}}, ["## T551 controls", ""]

    def say(*lines):
        md.extend(lines); (OUT / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(lines), flush=True)

    def save(): (OUT / "t551.json").write_text(json.dumps(res, indent=1) + "\n")

    def stop(verdict):
        res["verdict"] = verdict; save(); print("verdict:", verdict, flush=True); sys.exit()

    italian = Q.vx.bible("Italian")
    Q.TEXTS.update({n: Q.units(Q.cipher_letters(w)[:Q.LETTERS]) for n, w in (("bible", Q.vx.bible("Latin")), ("italian", italian))})
    assert Q.TEXTS["bible"] == M.U.UNITS["Latin"]
    Q.MODELS.update(Latin=(M.F.TRI, M.F.BI, M.F.ALPHA, M.R.QUAD, M.R.CTX3), Italian=Q.model(italian[20000:]))

    say("### 1. T535's A seed 610 (h .4) reproduced", "", "| Lines | Layout | Reader |", "|---|---|---:|")
    T, truth = make("bible", T535.CELL["h"], 610)
    old = RES / "t535" / "A_seed610"
    same = [C.F.dump(T) == Path(f"{old}.lines.jsonl").read_text(), S22.layout(T) == Path(f"{old}.layout.json").read_text()]
    rec = M.recover(T, truth, L, M.desks("revise", L, R_REV, 610)[0])
    res["reproduced"] = same
    say("| " + " | ".join("byte-identical" if s else "DIFFERS" for s in same) + f" | {rec:.2%} |")
    if not all(same): stop("control-failed")

    def jobs(pool, f, js):
        for j, x in pool.imap_unordered(f, js, 1):
            res["runs"].setdefault(key(j), {}).update(x); save()
            print(f.__name__, j, {k: x[k] for k in ("recovered", "near", "misses", "shared", "edges_changed", "undecodable") if k in x},
                  file=sys.stderr, flush=True)

    R = res["runs"]
    failed = lambda j: ("undecodable" in (x := R[key(j)])) or x["recovered"] < .99 or x["shared"] or x["edges_changed"]

    def table(title, js):
        say("", title, "", "| Plaintext | h | Seed | Recovered | Shared spellings | Entries with an edge changed | Near-repeat excess |",
            "|---|---:|---:|---:|---:|---:|---:|",
            *(f"| {LABEL[n]} | {h} | {i} | " + ("undecodable | - | - | - |" if "undecodable" in (x := R[key((n, h, i))]) else
              f"{x['recovered']:.2%} | {x['shared']} | {x['edges_changed']} | {x['near']:+.1%} |") for n, h, i in js))
        return [j for j in js if failed(j)]

    planted = [("bible", PLANT_H, i) for i in PLANT_SEEDS]
    fits = [("bible", h, i) for h in H_GRID for i in FIT]
    pool = multiprocessing.get_context("fork").Pool(2)
    jobs(pool, read_job, planted + fits)
    bad = table("### 2. Planted h .25, seeds 880-882", planted)
    if bad: stop("control-failed")
    bad = table("### 3. Reader and tables, fit texts", fits)
    elig = res["eligible"] = [h for h in H_GRID if not any(j[1] == h for j in bad)]
    if not elig or any("undecodable" in R[key(j)] for j in fits): stop("control-failed")
    target = statistics.median(R[key(j)]["near"] for j in planted)
    med, got = fit(R, elig, target)
    res["planted"] = {"h": PLANT_H, "target": target, "recovered_h": got}
    say("", f"Planted target near-repeat excess {target:+.1%}: fitted h {got} (planted {PLANT_H}; pass within .1).")
    if abs(got - PLANT_H) > .1: stop("control-failed")

    V.update(K533.measure(M.U.V[L])); res["voynich"] = V
    med, best = fit(R, elig, V["near"])
    res["fit_median_near"], res["chosen"] = med, best
    say("", f"Fit against Voynich A {V['near']:+.1%}: medians " + ", ".join(f"h {h} {m:+.1%}" for h, m in med.items()) + f". Chosen h {best}.")

    js = [(n, best, i) for n in NAMES for i in SEEDS]
    jobs(pool, read_job, js)
    bad = table("### 4. Reader and tables, verdict texts", js)
    say("", f"Verdict texts failing: {bad or 'none'}")
    if bad: stop("control-failed")
    pool.close(); pool.join()
    pool = multiprocessing.get_context("fork").Pool(2, initializer=hold, initargs=(dict(V),))
    jobs(pool, score_job, fits + js)  # fit texts are scored for the types graph
    pool.close(); pool.join()

    five = lambda n: [R[key((n, best, i))] for i in SEEDS]
    miss = res["median_misses"] = {n: statistics.median(len(x["misses"]) for x in five(n)) for n in NAMES}
    band = res["near_in_band"] = {n: sum("near" not in x["misses"] for x in five(n)) for n in NAMES}
    if any(miss[n] >= 3 or not band[n] for n in NAMES): stop("refuted")
    stop("favored" if all(miss[n] <= 1 and band[n] >= 3 for n in NAMES) else "undecided")
