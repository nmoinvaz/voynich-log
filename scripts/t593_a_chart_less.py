"""T593: T581's scribe, with section A following the chart at a lower share q. Plan: results/t593/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t593_a_chart_less.py REPO BIBLES WORK DL OUTDIR SLOTDL controls|fit|verdict"""
import json, multiprocessing, os, statistics, sys, tempfile
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t581_runon_less_lift as P  # noqa: E402

R, E, V, F = P.R, P.E, P.V, P.F
X, PH, QB = .5, .025, .7
QS, FIT, EXTRA, SEEDS = (.5, .4, .3, .2, .1), range(480, 483), range(483, 485), range(970, 975)
RES = HERE.parent / "results"


def set_q(qa):
    assert F is sys.modules["t489_fusion"] and E.P.LIFT.F is F  # scribe and reader read one dict
    F.Q.update(A=qa, B=QB)


def folder(q): return f"grid/q{round(q * 100):03d}"


def run(item):
    qa, L, seed, where = item
    set_q(qa)
    return item, R.run(((X, L, PH, seed), where))[1]


def pristine(item):
    """B by T581's own path, q never written."""
    seed, tmp = item
    assert F.Q == {"A": .5, "B": QB}
    out, E.OUT = E.OUT, Path(tmp)
    try: R.run(((X, "B", PH, seed), "."))
    finally: E.OUT = out
    return seed


def control(was):
    got = {}
    for q in (.5, .1):
        set_q(q)
        T, truth = R.make(X, "A", PH, 910)
        stem = RES / "t581/A_seed910"
        got[q] = [F.dump(T) == Path(f"{stem}.lines.jsonl").read_text(), R.S22.layout(T) == Path(f"{stem}.layout.json").read_text()]
        if q == .5:
            job = ("t572", 3, "A", PH, 910)
            ds = R.M.desks("revise", "A", E.RATE, 910)[0]
            x = {"identical": got[q], "recovered": E.read(T, truth, job, ds), "then": was, **E.checks(job, ds)}
    x["q010_identical"] = got[.1]
    return x


def pool(n, out): return multiprocessing.get_context("spawn").Pool(n, R.setup, (out,))


def work(p, items, res, out, name, voy):
    for (qa, L, seed, where), x in p.imap_unordered(run, [i for i in items if key(i) not in res], 1):
        if "undecodable" not in x: x["misses"] = V.T448.misses(x["t448"], voy[L]["t448"])
        res[key((qa, L, seed, where))] = x
        R.save(name, dict(sorted(res.items())))
        print(len(res), "/", len(items), key((qa, L, seed, where)), x.get("undecodable") or
              (round(x["recovered"], 4), round(x["gates"]["edge"], 3), round(x["t448"]["types"]), round(x["gates"]["single"], 3),
               x["misses"]), flush=True)
    return res


def key(item): return f"q{round(item[0] * 100):03d}_{item[1]}_seed{item[2]}"


def medians(xs):
    med = statistics.median
    ok = [x for x in xs if "undecodable" not in x]
    if not ok: return {"n": 0}
    return {"n": len(ok), "edge_excess": med(x["gates"]["edge"] for x in ok),
            "edge_in": sum("edge" not in x["misses"] for x in ok), "R_in": sum("R" not in x["misses"] for x in ok),
            "edge_mi": med(x["t448"]["edge"] for x in ok), "R": med(x["t448"]["R"] for x in ok),
            "types": med(x["t448"]["types"] for x in ok), "singletons": med(x["gates"]["single"] for x in ok),
            "CV": med(x["t448"]["CV"] for x in ok), "split": med(x["split"] for x in ok),
            "h2c": med(x["gates"]["h2c"] for x in ok), "h2g": med(x["gates"]["h2g"] for x in ok),
            "near": med(x["near"] for x in ok), "misses": med(len(x["misses"]) for x in ok),
            "reader": min(x["recovered"] for x in ok)}


def pick(cells, v):
    for c in cells.values():
        c["off_edge"] = abs(c["edge_excess"] - v["gates"]["edge"]) / v["gates"]["edge"] if c["n"] == len(FIT) else 9
        c["off_singletons"] = abs(c["singletons"] - v["gates"]["single"]) / v["gates"]["single"] if c["n"] == len(FIT) else 9
        c["eligible"] = c["off_edge"] <= .2 and c["off_singletons"] <= .15
    elig = [q for q, c in cells.items() if c["eligible"]]
    if elig:
        return min(elig, key=lambda q: (cells[q]["misses"], cells[q]["off_edge"] + cells[q]["off_singletons"], -float(q))), True
    return min(cells, key=lambda q: (max(cells[q]["off_edge"] / .2, cells[q]["off_singletons"] / .15), -float(q))), False


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    out = Path(sys.argv[5]).resolve(); stage = sys.argv[7]
    for q in QS: (out / folder(q)).mkdir(parents=True, exist_ok=True)
    R.setup(out)
    voy = {L: V.voynich(L) for L in "BA"} if stage != "controls" else None

    if stage == "controls":
        was = json.loads((RES / "t581/verdict.json").read_text())["x050_h025_A_seed910"]["recovered"]
        p = pool(1, out)
        x = p.apply(control, (was,))
        p.close(); p.join()
        ok = (all(x["identical"]) and x["recovered"] == was and was >= E.BAR
              and not (x["shared"] or x["edges_changed"] or x["over_cap"]))
        moved = not x["q010_identical"][0]
        md = ["## T593 controls", "", "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.", "",
              f"1. q .50, A seed 910, against `results/t581/A_seed910`: lines {'byte-identical' if x['identical'][0] else 'DIFFER'}, "
              f"layout {'byte-identical' if x['identical'][1] else 'DIFFERS'}; reader {x['recovered']:.4%}, recorded {was:.4%}; "
              f"shared {x['shared']}, edges changed {x['edges_changed']}, over limit {x['over_cap']} ({'pass' if ok else 'FAIL'}).",
              f"2. q .10, A seed 910: lines {'differ from' if moved else 'EQUAL'} the q .50 text ({'pass' if moved else 'FAIL'})."]
        (out / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
        R.save("controls.json", {"pass": ok and moved, "control": x})
        if not (ok and moved): sys.exit("control-failed")

    elif stage == "fit":
        assert R.load("controls.json")["pass"]
        items = [(q, "A", s, folder(q)) for q in QS for s in FIT] + [(.1, "A", s, folder(.1)) for s in EXTRA]
        res = R.load("fit_runs.json") if (out / "fit_runs.json").exists() else {}
        p = pool(2, out)
        work(p, items, res, out, "fit_runs.json", voy)
        p.close(); p.join()
        low = sorted(n for n, x in res.items() if not E.sound(x))
        undec = sorted(n for n, x in res.items() if "undecodable" in x)
        read = min(x["recovered"] for x in res.values() if "recovered" in x)
        line = (f"3. Reader on the {len(res) - len(undec)} fit texts: lowest {read:.4%}; under 98.5%, shared spelling, changed edge "
                f"or word over the limit: {', '.join(low) or 'none'}. Undecodable: {', '.join(undec) or 'none'} "
                f"({'FAIL' if low else 'pass'}).")
        with open(out / "controls.md", "a") as fh: fh.write(line + "\n")
        print(line)
        if low: sys.exit("control-failed")
        cells = {f"{q:.2f}": medians([res[key((q, "A", s))] for s in FIT]) for q in QS}
        chosen, eligible = pick(cells, voy["A"])
        above = [s for s in (*FIT, *EXTRA) if "edge" in (x := res[key((.1, "A", s))]).get("misses", [])
                 and x["t448"]["edge"] > voy["A"]["t448"]["edge"]]
        t = {"voynich": voy, "cells": cells, "chosen": float(chosen), "eligible": eligible, "q010_above": above,
             "refuted": len(above) >= 4}
        R.save("t593.json", t)
        for q, c in cells.items(): print(q, c)
        print("chosen", chosen, "eligible", eligible, "q .10 above band on", len(above), "of 5")

    elif stage == "verdict":
        t = R.load("t593.json")
        assert R.load("controls.json")["pass"] and not t["refuted"]
        qa = t["chosen"]
        items = [(qa, L, s, ".") for L in "AB" for s in SEEDS]
        res = R.load("verdict_runs.json") if (out / "verdict_runs.json").exists() else {}
        p = pool(2, out)
        work(p, items, res, out, "verdict_runs.json", voy)
        p.close(); p.join()
        with tempfile.TemporaryDirectory() as tmp:
            p = pool(2, out)
            p.map(pristine, [(s, tmp) for s in SEEDS], 1)
            p.close(); p.join()
            same = {s: all((Path(tmp) / f"B_seed{s}.{e}").read_bytes() == (out / f"B_seed{s}.{e}").read_bytes()
                           for e in ("lines.jsonl", "layout.json")) for s in SEEDS}
        low = sorted(n for n, x in res.items() if not E.sound(x))
        undec = sorted(n for n, x in res.items() if "undecodable" in x)
        read = min(x["recovered"] for x in res.values() if "recovered" in x)
        lines = [f"4. Reader on the {len(res) - len(undec)} verdict texts: lowest {read:.4%}; unsound: {', '.join(low) or 'none'}. "
                 f"Undecodable: {', '.join(undec) or 'none'} ({'FAIL' if low else 'pass'}).",
                 f"5. B seeds 970-974 by T593's path against T581's own path: {sum(same.values())}/5 byte-identical (lines and layout)."]
        with open(out / "controls.md", "a") as fh: fh.write("\n".join(lines) + "\n")
        print("\n".join(lines))
        if low: sys.exit("control-failed")
        a = medians([res[key((qa, "A", s))] for s in SEEDS]); b = medians([res[key((qa, "B", s))] for s in SEEDS])
        v = voy["A"]
        holds = {"all_seeds": a["n"] == 5 and b["n"] == 5, "edge": a.get("edge_in", 0) >= 4, "R": a.get("R_in", 0) >= 4,
                 "types": a["n"] > 0 and abs(a["types"] - v["t448"]["types"]) <= .10 * v["t448"]["types"],
                 "singletons": a["n"] > 0 and abs(a["singletons"] - v["gates"]["single"]) <= .10 * v["gates"]["single"],
                 "misses": a["n"] > 0 and a["misses"] <= 2, "B_identical": all(same.values())}
        t.update(verdict_medians={"A": a, "B": b}, holds=holds, b_identical=same,
                 verdict="favored" if t["eligible"] and all(holds.values()) else "undecided")
        R.save("t593.json", t)
        print("verdict:", t["verdict"], holds, a, b, sep="\n")
