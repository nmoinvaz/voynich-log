"""T572: T565's four-table scribe with T557's inner pen lift. Plan: results/t572/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t572_tables_lift.py REPO BIBLES WORK DL OUTDIR SLOTDL controls|grid|verdict|agrid"""
import json, multiprocessing, os, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t565_fewer_tables as T  # noqa: E402
import t557_lift_boundary as B  # noqa: E402

V, C, K, M, F, U, S22, T448 = T.V, T.C, T.K, T.M, T.F, T.U, T.V.S22, T.T448
LIFT, W = B.E, B.W  # t546, t544
DOSES, FIT, SEEDS, BAR, TABLES = (0.0, .025, .05, .1), range(480, 483), range(850, 855), .985, 4
PF, PO, RATE = .85, .3, T.RATE
FINAL = "ynrlmgbu"
RES = HERE.parent / "results"
FUSED = []  # T535's run-together placement


def setup(out):
    global OUT
    OUT = Path(out)
    T.setup()
    FUSED.append(F.place)
    LIFT.FINAL.update(FINAL); LIFT.chance = B.chance
    readings = W.readings

    def told(g, c, q):
        return readings(g, c, q if c is None or U.CHARTS[F.CHART][c] in T.KEEP else 0)

    W.readings = told


def make(job):
    """ph None keeps T535's spacing; a number lifts the pen with that chance inside an entry."""
    k, L, ph, seed = job
    if ph is None:
        F.place = FUSED[0]
        return T.gen(k, L, seed)
    T.desk(k); F.place = B.place
    return B.generate("between", L, PF, PO, seed, ph)


def read(X, truth, job, ds):
    k, L, ph, seed = job
    return M.recover(X, truth, L, ds) if ph is None else LIFT.recover(X, truth, L, ds)


def name(job):
    _, L, ph, seed = job
    return f"h{round(ph * 1000):03d}_{L}_seed{seed}"


def key(job): return name(job)


def run(item):
    job, folder = item
    try: X, truth = make(job)
    except (RuntimeError, ValueError) as e: return job, {"undecodable": str(e)}
    k, L, ph, seed = job
    ds = M.desks("revise", L, RATE, seed)[0]
    stem = OUT / folder / (f"{L}_seed{seed}" if folder == "." else name(job))
    Path(f"{stem}.lines.jsonl").write_text(F.dump(X)); Path(f"{stem}.layout.json").write_text(S22.layout(X))
    x = V.measure(X, L)
    x.update(recovered=read(X, truth, job, ds), shared=S22.shared(ds), cards=T.D.deck("fixed", 2),
             edges_changed=sum(K.ends(s) != K.ends(M.BASE[c]) for d in ds for c, s in d.G.items()))
    return job, x


def control(item):
    job, ref, was = item
    X, truth = make(job)
    same = [F.dump(X) == Path(f"{ref}.lines.jsonl").read_text(), S22.layout(X) == Path(f"{ref}.layout.json").read_text()]
    ds = M.desks("revise", job[1], RATE, job[3])[0]
    return job, {"identical": same, "recovered": read(X, truth, job, ds), "then": was, "shared": S22.shared(ds),
                 "edges_changed": sum(K.ends(s) != K.ends(M.BASE[c]) for d in ds for c, s in d.G.items())}


def load(name): return json.loads((OUT / name).read_text())
def save(name, x): (OUT / name).write_text(json.dumps(x, indent=1) + "\n")


def sound(x, job_name):
    return "undecodable" in x or (x["recovered"] >= BAR and not x["shared"] and not x["edges_changed"])


def pooled(pool, jobs, folder, out, voy=None):
    (OUT / folder).mkdir(exist_ok=True)
    res = {}
    for job, x in pool.imap_unordered(run, [(j, folder) for j in jobs], 1):
        if voy and "undecodable" not in x: x["misses"] = T448.misses(x["t448"], voy[job[1]]["t448"])
        res[key(job)] = x
        save(out, dict(sorted(res.items())))
        print(len(res), "/", len(jobs), key(job), x.get("undecodable") or (round(x["recovered"], 4), round(x["split"], 3),
              round(x["t448"]["types"]), round(x["gates"]["edge"], 3), x.get("misses")), flush=True)
    return res


def off(x, voy):
    """Relative errors of edge excess and split share."""
    return abs(x["edge"] - voy["gates"]["edge"]) / voy["gates"]["edge"], abs(x["split"] - voy["split"]) / voy["split"]


def choose(grid, voy):
    med = statistics.median
    cells = {}
    for ph in DOSES:
        xs = [grid[key((TABLES, "B", ph, s))] for s in FIT]
        if any("undecodable" in x for x in xs): cells[ph] = {"undecodable": True, "eligible": False, "near": False}; continue
        c = {"reader": min(x["recovered"] for x in xs), "misses": med(len(T448.misses(x["t448"], voy["t448"])) for x in xs),
             "edge": med(x["gates"]["edge"] for x in xs), "split": med(x["split"] for x in xs),
             "types": med(x["t448"]["types"] for x in xs), "singletons": med(x["gates"]["single"] for x in xs)}
        c["off_edge"], c["off_split"] = off(c, voy)
        c["eligible"] = c["off_edge"] <= .2 and c["off_split"] <= .15
        c["near"] = max(c["off_edge"], c["off_split"]) <= .25
        cells[ph] = c
    order = lambda p: (cells[p]["misses"], cells[p]["off_edge"] + cells[p]["off_split"], p)
    for tier in ("eligible", "near"):
        pool = [p for p, c in cells.items() if c[tier]]
        if pool: return cells, min(pool, key=order), tier
    ran = [p for p, c in cells.items() if "misses" in c]
    return cells, min(ran, key=lambda p: (max(cells[p]["off_edge"], cells[p]["off_split"]), p)), "none"


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    out = Path(sys.argv[5]).resolve(); stage = sys.argv[7]
    (out / "grid").mkdir(parents=True, exist_ok=True)
    setup(out)
    pool = multiprocessing.get_context("spawn").Pool(2, setup, (out,))

    if stage == "controls":
        words = V.SC.words(V.SC.structure("B"))
        total = LIFT.collections.Counter(g for w in words for g in w); last = LIFT.collections.Counter(w[-1] for w in words)
        final = sorted(g for g in total if 2 * last[g] >= total[g])
        ok = final == sorted(FINAL)
        md = ["## T572 controls", "", "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.", "",
              f"0. Final set from Voynich B words: {' '.join(final)} ({'pass' if ok else 'FAIL'})."]
        old63, old65 = json.loads((RES / "t563/t563.json").read_text())["runs"], json.loads((RES / "t565/verdict.json").read_text())
        jobs = [((6, L, ph, 780), str(RES / f"t563/h{round(ph * 100):03d}_{L}_seed780"), old63[f"{L}|{ph}|780"]["recovered"])
                for L in "BA" for ph in (0.0, .1)]
        jobs.append(((TABLES, "B", None, 800), str(RES / "t565/B_seed800"), old65["B_k4_seed800"]["recovered"]))
        got = dict(pool.map(control, jobs, 1))
        rows = []
        for n, (job, ref, was) in enumerate(jobs):
            k, L, ph, seed = job; x = got[job]
            good = all(x["identical"]) and x["recovered"] == was and was >= BAR and not x["shared"] and not x["edges_changed"]
            ok &= good; rows.append({"job": job, **x, "pass": good})
            md.append(f"{1 if ph is not None else 2}. {k} tables, {'lift off' if ph is None else f'p_h {ph}'}, section {L}, seed {seed}, "
                      f"against `{Path(ref).relative_to(RES.parent)}`: lines {'byte-identical' if x['identical'][0] else 'DIFFER'}, "
                      f"layout {'byte-identical' if x['identical'][1] else 'DIFFERS'}; reader {x['recovered']:.4%}, recorded {was:.4%}; "
                      f"shared {x['shared']}, edges changed {x['edges_changed']} ({'pass' if good else 'FAIL'}).")
        (OUT / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
        save("controls.json", {"pass": ok, "rows": rows})
        if not ok: sys.exit("control-failed")

    elif stage == "grid":
        assert load("controls.json")["pass"]
        res = pooled(pool, [(TABLES, "B", ph, s) for ph in DOSES for s in FIT], "grid", "grid.json")
        bad = [n for n, x in res.items() if not sound(x, n)]
        print("unsound:", bad)
        if bad: sys.exit("control-failed")

    elif stage == "verdict":
        grid = load("grid.json")
        assert load("controls.json")["pass"] and all(sound(x, n) for n, x in grid.items())
        voy = {L: V.voynich(L) for L in "BA"}
        cells, ph, tier = choose(grid, voy["B"])
        res = {"voynich": voy, "cells": cells, "chosen": ph, "tier": tier}
        save("t572.json", res)
        print("chosen", ph, tier, flush=True)
        ver = pooled(pool, [(TABLES, L, ph, s) for L in "BA" for s in SEEDS], ".", "verdict.json", voy)
        med, out_, ok = statistics.median, {}, True
        for L in "BA":
            xs = [ver[key((TABLES, L, ph, s))] for s in SEEDS]
            if any("undecodable" in x for x in xs): out_[L] = {"undecodable": True}; ok = False; continue
            c = {"edge_trait": sum("edge" not in x["misses"] for x in xs), "R_trait": sum("R" not in x["misses"] for x in xs),
                 "types": med(x["t448"]["types"] for x in xs), "split": med(x["split"] for x in xs),
                 "edge": med(x["gates"]["edge"] for x in xs), "misses": med(len(x["misses"]) for x in xs),
                 "reader": min(x["recovered"] for x in xs)}
            want = voy[L]["t448"]["types"]
            c["holds"] = {"edge": c["edge_trait"] >= 4, "R": c["R_trait"] >= 4, "types": abs(c["types"] - want) <= .10 * want,
                          "split": abs(c["split"] - voy[L]["split"]) <= .25 * voy[L]["split"],
                          "misses": c["misses"] <= {"B": 1, "A": 2}[L]}
            ok &= all(c["holds"].values())
            out_[L] = c
        res["medians"] = out_
        low = not all(sound(x, n) for n, x in ver.items())
        res["verdict"] = "control-failed" if low else "refuted" if tier == "none" else "favored" if ok else "undecided"
        save("t572.json", res)
        print("verdict:", res["verdict"], out_, flush=True)

    elif stage == "agrid":
        voy = load("t572.json")["voynich"]
        pooled(pool, [(TABLES, "A", ph, s) for ph in DOSES for s in FIT], "grid", "agrid.json", voy)

    pool.close(); pool.join()
