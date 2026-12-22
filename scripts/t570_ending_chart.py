"""T570: T565's scribe with a chart that sends common endings to seldom-dealt tables. Plan: results/t570/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t570_ending_chart.py REPO BIBLES WORK DL OUTDIR SLOTDL controls|grid|recover|verdict"""
import collections, json, os, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t566_redrawn_chart as P  # noqa: E402

B, M, N, U, F, S22, T448, V, R2 = P.B, P.M, P.N, P.U, P.F, P.S22, P.T448, P.V, P.R2
B.K_GRID, B.HIDDEN = (4, 3), (3, 521)
SEEDS = range(830, 835)
PLAN = {6: "gamma2 beta3 beta2 gamma1 beta1", 4: "beta3 beta1 alpha beta2 beta3", 3: "beta2 alpha beta2 beta1 beta1"}
USE_R2 = False


def endings():
    lines = (HERE.parent / "results/t535/B_seed610.lines.jsonl").read_text().splitlines()
    return collections.Counter(N.cls(w[-1]) for ln in lines for w in json.loads(ln))


def rule_chart():
    """For the tables on the desk: commonest ending to the fewest-carded table, and so on round."""
    count, cards = endings(), B.D.deck("fixed", 2)
    ranked = sorted(N.CLASSES, key=lambda c: (-count[c], N.CLASSES.index(c)))
    tables = sorted(B.KEEP, key=lambda t: (cards[t], -B.ORDER.index(t)))
    chart = {c: tables[i % len(tables)] for i, c in enumerate(ranked)}
    return {c: chart[c] for c in N.CLASSES}


def desk(k):
    P.put_away(k)
    U.CHARTS[F.CHART] = R2 if USE_R2 else rule_chart()


B.desk = desk


def chart_of(k):
    desk(k)
    chart = U.CHARTS[F.CHART]
    assert " ".join(chart[c] for c in N.CLASSES) == PLAN[k]
    return chart


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    B.setup()
    OUT = B.OUT = U.OUT; OUT.mkdir(parents=True, exist_ok=True); RES = HERE.parent / "results"
    stage = sys.argv[7]
    med = statistics.median
    charts = {k: chart_of(k) for k in (6, 4, 3)}

    if stage == "controls":
        (OUT / "controls.md").unlink(missing_ok=True)
        USE_R2 = True
        T, truth = B.gen(6, "B", 610)
        same = [F.dump(T) == (RES / "t535/B_seed610.lines.jsonl").read_text(), S22.layout(T) == (RES / "t535/B_seed610.layout.json").read_text()]
        rec = M.recover(T, truth, "B", M.desks("revise", "B", B.RATE, 610)[0])
        ok = all(same) and rec >= .99
        B.say("controls.md", "## T570 controls", "", "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.", "",
              "Rule charts: " + "; ".join(f"k {k}: " + ", ".join(f"{c} -> {t}" for c, t in x.items()) for k, x in charts.items()) + ".", "",
              f"1. Chart set to r2, against T535 B seed 610: lines {'byte-identical' if same[0] else 'DIFFER'}, "
              f"layout {'byte-identical' if same[1] else 'DIFFERS'}.",
              f"2. Reader on that text: {rec:.2%} ({'pass' if rec >= .99 else 'FAIL'}).")
        B.save("controls.json", {"reproduced": same, "reader": rec, "pass": ok})
        if not ok: sys.exit("control-failed")

    elif stage == "grid":
        assert B.load("controls.json")["pass"]
        B.pooled([(k, "B", i) for k in (6, 4, 3) for i in B.FIT], "grid", OUT / "grid.json")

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
        grid, hidden = B.load("grid.json"), B.load("hidden.json")
        voy = {L: V.voynich(L) for L in "BA"}
        P.scored(grid.values(), "B", voy); B.save("grid.json", grid)
        P.scored(hidden.values(), "B", voy); B.save("hidden.json", hidden)
        cells, best = B.fit(grid, voy["B"])
        ratio = {}
        for k in (6, *B.K_GRID):  # k 6 is descriptive
            xs = [grid[B.key((k, "B", i))] for i in B.FIT]
            if not any("undecodable" in x for x in xs):
                ratio[k] = med(x["gates"]["edge"] for x in xs) / voy["B"]["gates"]["edge"]
        refuted = all(ratio.get(k, 0) < .7 for k in B.K_GRID)
        res = {"voynich": voy, "charts": charts, "endings": endings(), "cells": cells, "chosen": best, "edge_ratio": ratio}
        if best is None:
            res["verdict"] = "refuted" if refuted else "undecided"; B.save("t570.json", res); print("verdict:", res["verdict"]); sys.exit()
        B.save("t570.json", res)
        ver = B.pooled([(best, L, i) for L in "BA" for i in SEEDS], ".", OUT / "verdict.json")
        out, ok, low = {}, True, False
        for L in "BA":
            xs = [ver[B.key((best, L, i))] for i in SEEDS]
            P.scored(xs, L, voy)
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
        B.save("t570.json", res)
        print("verdict:", res["verdict"], ratio, out, flush=True)
