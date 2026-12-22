"""T566: T565's scribe with the r2 chart redrawn over the tables he keeps. Plan: results/t566/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t566_redrawn_chart.py REPO BIBLES WORK DL OUTDIR SLOTDL controls|grid|recover|verdict"""
import os, random, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t565_fewer_tables as B  # noqa: E402

E, M, N, U, F, SC, S22, T448, V = B.E, B.M, B.N, B.U, B.F, B.SC, B.S22, B.T448, B.V
B.K_GRID, B.HIDDEN = (4, 3), (3, 521)
SEEDS = range(810, 815)
R2 = dict(U.CHARTS[F.CHART])
put_away = B.desk


def redraw(k):
    """T466's draw of r2, over the k tables on the desk."""
    rnd = random.Random(4662)
    return {c: rnd.choice(B.ORDER[:k]) for c in N.CLASSES}


def desk(k):
    put_away(k)
    U.CHARTS[F.CHART] = redraw(k)


B.desk = desk


def scored(results, L, voy):
    """Add each text's missed traits against the Voynich of section L."""
    for x in results:
        if "undecodable" not in x: x["missed"] = T448.misses(x["t448"], voy[L]["t448"])


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    B.setup()
    OUT = B.OUT = U.OUT; OUT.mkdir(parents=True, exist_ok=True); RES = HERE.parent / "results"
    stage = sys.argv[7]
    med = statistics.median

    if stage == "controls":
        (OUT / "controls.md").unlink(missing_ok=True)
        chart_same = redraw(6) == R2
        T, truth = B.gen(6, "B", 610)
        same = [F.dump(T) == (RES / "t535/B_seed610.lines.jsonl").read_text(), S22.layout(T) == (RES / "t535/B_seed610.layout.json").read_text()]
        rec = M.recover(T, truth, "B", M.desks("revise", "B", B.RATE, 610)[0])
        ok = chart_same and all(same) and rec >= .99
        B.say("controls.md", "## T566 controls", "", "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.", "",
              "Charts: " + "; ".join(f"k {k}: " + ", ".join(f"{c} -> {t}" for c, t in redraw(k).items()) for k in (6, 4, 3)) + ".", "",
              f"1. Rebuilt chart at six tables {'equals' if chart_same else 'DIFFERS FROM'} r2. Against T535 B seed 610: lines "
              f"{'byte-identical' if same[0] else 'DIFFER'}, layout {'byte-identical' if same[1] else 'DIFFERS'}.",
              f"2. Reader on that text: {rec:.2%} ({'pass' if rec >= .99 else 'FAIL'}).")
        B.save("controls.json", {"chart": chart_same, "reproduced": same, "reader": rec, "pass": ok})
        if not ok: sys.exit("control-failed")

    elif stage == "grid":
        assert B.load("controls.json")["pass"]
        B.pooled([(k, "B", i) for k in B.K_GRID for i in B.FIT], "grid", OUT / "grid.json")

    elif stage == "recover":
        grid = B.load("grid.json")
        k, seed = B.HIDDEN
        target = B.pooled([(k, "B", seed)], "hidden", OUT / "hidden.json")[B.key((k, "B", seed))]
        cells, best = B.fit(grid, target)
        ok = best == k and target["recovered"] >= .99
        B.say("controls.md", f"3. Hidden setting: a text at k {k}, seed {seed} (reader {target['recovered']:.2%}), fitted as if it were the manuscript. "
              f"The rule picks {'none' if best is None else f'k {best}'} ({'pass' if ok else 'FAIL'}).", "", *B.table(cells, best))
        B.save("recover.json", {"hidden": B.HIDDEN, "picked": best, "pass": ok, "cells": cells})
        if not ok: sys.exit("control-failed")

    elif stage == "verdict":
        assert B.load("recover.json")["pass"]
        grid = B.load("grid.json")
        voy = {L: V.voynich(L) for L in "BA"}
        scored(grid.values(), "B", voy); B.save("grid.json", grid)
        cells, best = B.fit(grid, voy["B"])
        ratio = {}
        for k in B.K_GRID:
            xs = [grid[B.key((k, "B", i))] for i in B.FIT]
            if not any("undecodable" in x for x in xs):
                ratio[k] = cells[k]["edge_excess"] = med(x["gates"]["edge"] for x in xs)
                ratio[k] /= voy["B"]["gates"]["edge"]
        refuted = all(ratio.get(k, 0) < .6 for k in B.K_GRID)
        res = {"voynich": voy, "charts": {k: redraw(k) for k in (6, 4, 3)}, "cells": cells, "chosen": best, "edge_ratio": ratio}
        if best is None:
            res["verdict"] = "refuted" if refuted else "undecided"; B.save("t566.json", res); print("verdict:", res["verdict"]); sys.exit()
        B.save("t566.json", res)
        ver = B.pooled([(best, L, i) for L in "BA" for i in SEEDS], ".", OUT / "verdict.json")
        out, ok, low = {}, True, False
        for L in "BA":
            xs = [ver[B.key((best, L, i))] for i in SEEDS]
            scored(xs, L, voy)
            if any("undecodable" in x for x in xs): low = True; out[L] = {"undecodable": True}; continue
            t = voy[L]
            c = {name: med(map(get, xs)) for name, (get, _) in V.VOCAB.items()}
            c["both"] = sum(not {"edge", "R"} & set(x["missed"]) for x in xs)
            c["misses"] = med(len(x["missed"]) for x in xs)
            c["reader"] = min(x["recovered"] for x in xs)
            c["types_ok"] = abs(c["types"] - t["t448"]["types"]) <= .10 * t["t448"]["types"]
            c["split_ok"] = abs(c["split"] - t["split"]) <= .25 * t["split"]
            out[L] = c
            low |= c["reader"] < .99
            ok &= c["both"] >= 4 and c["types_ok"] and c["split_ok"] and c["misses"] <= {"B": 2, "A": 3}[L]
        B.save("verdict.json", ver)
        res["medians"] = out
        res["verdict"] = "control-failed" if low else "refuted" if refuted else "favored" if ok else "undecided"
        B.save("t566.json", res)
        print("verdict:", res["verdict"], ratio, out, flush=True)
