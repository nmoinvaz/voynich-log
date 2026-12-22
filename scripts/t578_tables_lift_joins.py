"""T578: T572's four-table scribe with the inner pen lift and T535's run-together words. Plan: results/t578/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t578_tables_lift_joins.py REPO BIBLES WORK DL OUTDIR SLOTDL controls|grid|verdict|agrid"""
import json, multiprocessing, os, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t572_tables_lift as P  # noqa: E402

T, B, LIFT, V, F, T448 = P.T, P.B, P.LIFT, P.V, P.F, P.T448
DOSES, FIT, SEEDS, TABLES = (.025, .05, .1), range(480, 483), range(880, 885), P.TABLES
JOIN = T.JOIN
HABIT = {"f": JOIN}
RES = HERE.parent / "results"


def chance(glyph, prefix):
    """Between entries the run-together habit can cancel a lift; inside an entry only the lift acts."""
    p = B.chance(glyph, prefix)
    return p if prefix else p * (1 - HABIT["f"])


def setup(out):
    P.setup(out)
    LIFT.chance = chance


def control(item):
    f, job = item
    HABIT["f"] = f
    return P.control(job)


def near(c, voy):
    """Largest relative error of types, edge excess and split share."""
    return max(abs(c["types"] - voy["t448"]["types"]) / voy["t448"]["types"], *P.off(c, voy))


def choose(grid, voy):
    med = statistics.median
    cells = {}
    for ph in DOSES:
        xs = [grid[P.key((TABLES, "B", ph, s))] for s in FIT]
        if any("undecodable" in x for x in xs): cells[ph] = {"undecodable": True, "eligible": False, "near": False}; continue
        c = {"reader": min(x["recovered"] for x in xs), "misses": med(len(T448.misses(x["t448"], voy["t448"])) for x in xs),
             "edge": med(x["gates"]["edge"] for x in xs), "split": med(x["split"] for x in xs),
             "types": med(x["t448"]["types"] for x in xs), "CV": med(x["t448"]["CV"] for x in xs)}
        c["off_edge"], c["off_split"] = P.off(c, voy)
        c["off_types"] = abs(c["types"] - voy["t448"]["types"]) / voy["t448"]["types"]
        c["eligible"] = c["off_edge"] <= .2 and c["off_split"] <= .15
        c["near"] = near(c, voy) <= .25
        cells[ph] = c
    order = lambda p: (cells[p]["misses"], cells[p]["off_edge"] + cells[p]["off_split"], p)
    for tier in ("eligible", "near"):
        pool = [p for p, c in cells.items() if c[tier]]
        if pool: return cells, min(pool, key=order), tier
    ran = [p for p, c in cells.items() if "misses" in c]
    return cells, min(ran, key=lambda p: (near(cells[p], voy), p)), "none"


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    out = Path(sys.argv[5]).resolve(); stage = sys.argv[7]
    (out / "grid").mkdir(parents=True, exist_ok=True)
    setup(out)
    voy = {L: V.voynich(L) for L in "BA"} if stage != "controls" else None
    pool = multiprocessing.get_context("spawn").Pool(2, setup, (out,))

    if stage == "controls":
        old72, old65 = json.loads((RES / "t572/verdict.json").read_text()), json.loads((RES / "t565/verdict.json").read_text())
        jobs = [(0.0, ((TABLES, L, .1, 850), str(RES / f"t572/{L}_seed850"), old72[f"h100_{L}_seed850"]["recovered"])) for L in "BA"]
        jobs.append((JOIN, ((TABLES, "B", None, 800), str(RES / "t565/B_seed800"), old65["B_k4_seed800"]["recovered"])))
        got = pool.map(control, jobs, 1)
        md = ["## T578 controls", "", "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.", ""]
        rows, ok = [], True
        for (f, (_, ref, was)), (job, x) in zip(jobs, got):
            k, L, ph, seed = job
            good = all(x["identical"]) and x["recovered"] == was and was >= P.BAR and not x["shared"] and not x["edges_changed"]
            ok &= good; rows.append({"job": job, "f": f, **x, "pass": good})
            md.append(f"{1 if ph is not None else 2}. {k} tables, {'lift off' if ph is None else f'p_h {ph}'}, f {f:g}, section {L}, "
                      f"seed {seed}, against `{Path(ref).relative_to(RES.parent)}`: lines "
                      f"{'byte-identical' if x['identical'][0] else 'DIFFER'}, layout {'byte-identical' if x['identical'][1] else 'DIFFERS'}; "
                      f"reader {x['recovered']:.4%}, recorded {was:.4%}; shared {x['shared']}, edges changed {x['edges_changed']} "
                      f"({'pass' if good else 'FAIL'}).")
        P.OUT = out
        (out / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
        P.save("controls.json", {"pass": ok, "rows": rows})
        if not ok: sys.exit("control-failed")

    elif stage == "grid":
        assert P.load("controls.json")["pass"]
        res = P.pooled(pool, [(TABLES, "B", ph, s) for ph in DOSES for s in FIT], "grid", "grid.json", voy)
        bad = [n for n, x in res.items() if not P.sound(x, n)]
        print("unsound:", bad)
        if bad: sys.exit("control-failed")

    elif stage == "verdict":
        grid = P.load("grid.json")
        assert P.load("controls.json")["pass"] and all(P.sound(x, n) for n, x in grid.items())
        cells, ph, tier = choose(grid, voy["B"])
        refuted = not any(c["near"] for c in cells.values())
        res = {"voynich": voy, "cells": cells, "chosen": ph, "tier": tier}
        P.save("t578.json", res)
        print("chosen", ph, tier, "refuted on fit" if refuted else "", flush=True)
        ver = P.pooled(pool, [(TABLES, L, ph, s) for L in "BA" for s in SEEDS], ".", "verdict.json", voy)
        med, med_, ok = statistics.median, {}, True
        for L in "BA":
            xs = [ver[P.key((TABLES, L, ph, s))] for s in SEEDS]
            if any("undecodable" in x for x in xs): med_[L] = {"undecodable": True}; ok = False; continue
            c = {"edge_trait": sum("edge" not in x["misses"] for x in xs), "R_trait": sum("R" not in x["misses"] for x in xs),
                 "types": med(x["t448"]["types"] for x in xs), "split": med(x["split"] for x in xs),
                 "edge": med(x["gates"]["edge"] for x in xs), "misses": med(len(x["misses"]) for x in xs),
                 "reader": min(x["recovered"] for x in xs)}
            want = voy[L]["t448"]["types"]
            c["holds"] = {"edge": c["edge_trait"] >= 4, "R": c["R_trait"] >= 4, "types": abs(c["types"] - want) <= .10 * want,
                          "split": abs(c["split"] - voy[L]["split"]) <= .25 * voy[L]["split"],
                          "misses": c["misses"] <= {"B": 1, "A": 2}[L]}
            ok &= all(c["holds"].values())
            med_[L] = c
        res["medians"] = med_
        low = not all(P.sound(x, n) for n, x in ver.items())
        res["verdict"] = "control-failed" if low else "refuted" if refuted else "favored" if ok else "undecided"
        P.save("t578.json", res)
        print("verdict:", res["verdict"], med_, flush=True)

    elif stage == "agrid":
        P.pooled(pool, [(TABLES, "A", ph, s) for ph in DOSES for s in FIT], "grid", "agrid.json", voy)

    pool.close(); pool.join()
