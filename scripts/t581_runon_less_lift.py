"""T581: T580's scribe runs on to a third unit more often and lifts inside an entry less often. Plan: results/t581/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t581_runon_less_lift.py REPO BIBLES WORK DL OUTDIR SLOTDL controls|grid|verdict"""
import json, multiprocessing, os, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t580_soft_cap_run_on as R  # noqa: E402

E, V, F = R.E, R.V, R.F
XS, DOSES, FIT, SEEDS = (.5, .75), (.025, .0375), range(480, 483), range(910, 915)
RES = HERE.parent / "results"


def choose(grid, voy):
    med = statistics.median
    cells = {}
    for x_ in XS:
        for ph in DOSES:
            xs = [grid[R.name((x_, "B", ph, s))] for s in FIT]
            key = f"{x_}|{ph}"
            if any("undecodable" in x for x in xs):
                cells[key] = {"x": x_, "ph": ph, "undecodable": True, "eligible": False, "near_all": False}; continue
            c = {"x": x_, "ph": ph, "reader": min(x["recovered"] for x in xs), "misses": med(len(x["misses"]) for x in xs),
                 "edge": med(x["gates"]["edge"] for x in xs), "split": med(x["split"] for x in xs),
                 "types": med(x["t448"]["types"] for x in xs), "CV": med(x["t448"]["CV"] for x in xs),
                 "singletons": med(x["gates"]["single"] for x in xs)}
            c["off_types"], c["off_edge"], c["off_split"], c["off_singletons"] = R.errors(c, voy)
            c["eligible"] = c["off_edge"] <= .2 and c["off_split"] <= .15 and c["off_singletons"] <= .15
            c["near_all"] = max(R.errors(c, voy)) <= .25
            cells[key] = c
    order = lambda n: (cells[n]["misses"], cells[n]["off_edge"] + cells[n]["off_split"], cells[n]["ph"], cells[n]["x"])
    for tier, flag in (("eligible", "eligible"), ("near", "near_all")):
        pool = [n for n, c in cells.items() if c[flag]]
        if pool: return cells, min(pool, key=order), tier
    ran = [n for n, c in cells.items() if "misses" in c]
    return cells, min(ran, key=lambda n: (max(R.errors(cells[n], voy)), cells[n]["ph"], cells[n]["x"])), "none"


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    out = Path(sys.argv[5]).resolve(); stage = sys.argv[7]
    (out / "grid").mkdir(parents=True, exist_ok=True)
    R.setup(out)
    voy = {L: V.voynich(L) for L in "BA"} if stage != "controls" else None
    pool = multiprocessing.get_context("spawn").Pool(2, R.setup, (out,))

    if stage == "controls":
        was = json.loads((RES / "t580/verdict.json").read_text())["x025_h050_B_seed900"]["recovered"]
        job = (.25, .05, 900, str(RES / "t580/B_seed900"), was)
        _, x = pool.apply(R.control, (job,))
        ok = (all(x["identical"]) and x["recovered"] == was and was >= E.BAR
              and not (x["shared"] or x["edges_changed"] or x["over_cap"]))
        md = ["## T581 controls", "", "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.", "",
              f"1. x 0.25, p_h 0.05, B seed 900, against `results/t580/B_seed900`: lines "
              f"{'byte-identical' if x['identical'][0] else 'DIFFER'}, layout {'byte-identical' if x['identical'][1] else 'DIFFERS'}; "
              f"reader {x['recovered']:.4%}, recorded {was:.4%}; shared {x['shared']}, edges changed {x['edges_changed']}, "
              f"over limit {x['over_cap']} ({'pass' if ok else 'FAIL'}).",
              "2. The reader bar of 98.5% is checked on every later text (`grid.json`, `verdict.json`)."]
        (out / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
        R.save("controls.json", {"pass": ok, "control": x})
        if not ok: sys.exit("control-failed")

    elif stage == "grid":
        assert R.load("controls.json")["pass"]
        res = R.pooled(pool, [(x, "B", ph, s) for x in XS for ph in DOSES for s in FIT], "grid", "grid.json", voy)
        bad = [n for n, x in res.items() if not E.sound(x)]
        print("unsound:", bad)
        if bad: sys.exit("control-failed")

    elif stage == "verdict":
        grid = R.load("grid.json")
        assert R.load("controls.json")["pass"] and all(map(E.sound, grid.values()))
        cells, pick, tier = choose(grid, voy["B"])
        refuted = not any(c["near_all"] for c in cells.values())
        x_, ph = cells[pick]["x"], cells[pick]["ph"]
        res = {"voynich": voy, "cells": cells, "chosen": {"x": x_, "ph": ph}, "tier": tier}
        R.save("t581.json", res)
        print("chosen", pick, tier, "refuted on fit" if refuted else "", flush=True)
        ver = R.pooled(pool, [(x_, L, ph, s) for L in "BA" for s in SEEDS], ".", "verdict.json", voy)
        med, meds, ok = statistics.median, {}, True
        for L in "BA":
            xs = [ver[R.name((x_, L, ph, s))] for s in SEEDS]
            if any("undecodable" in x for x in xs): meds[L] = {"undecodable": True}; ok = False; continue
            c = {"edge_trait": sum("edge" not in x["misses"] for x in xs), "R_trait": sum("R" not in x["misses"] for x in xs),
                 "types": med(x["t448"]["types"] for x in xs), "singletons": med(x["gates"]["single"] for x in xs),
                 "split": med(x["split"] for x in xs), "edge": med(x["gates"]["edge"] for x in xs),
                 "misses": med(len(x["misses"]) for x in xs), "reader": min(x["recovered"] for x in xs)}
            types, single = voy[L]["t448"]["types"], voy[L]["gates"]["single"]
            c["holds"] = {"edge": c["edge_trait"] >= 4, "R": c["R_trait"] >= 4, "types": abs(c["types"] - types) <= .10 * types,
                          "singletons": abs(c["singletons"] - single) <= .10 * single,
                          "split": abs(c["split"] - voy[L]["split"]) <= .25 * voy[L]["split"],
                          "misses": c["misses"] <= {"B": 1, "A": 2}[L]}
            ok &= all(c["holds"].values())
            meds[L] = c
        res["medians"] = meds
        res["misses"] = {n: x.get("misses") for n, x in sorted({**grid, **ver}.items())}
        low = not all(map(E.sound, ver.values()))
        res["verdict"] = "control-failed" if low else "refuted" if refuted else "favored" if ok else "undecided"
        R.save("t581.json", res)
        print("verdict:", res["verdict"], meds, flush=True)

    pool.close(); pool.join()
