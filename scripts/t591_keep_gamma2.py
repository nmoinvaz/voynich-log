"""T591: T581's scribe with gamma2 kept in place of beta3 and named after r. Plan: results/t591/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t591_keep_gamma2.py REPO BIBLES WORK DL OUTDIR SLOTDL controls|generate|score"""
import json, multiprocessing, os, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t581_runon_less_lift as P  # noqa: E402

R, E, V, F = P.R, P.E, P.V, P.F
T, U = E.P.T, E.P.T.U
X, PH, SEEDS = .5, .025, range(960, 965)
RES = HERE.parent / "results"
R2 = dict(U.CHARTS[F.CHART])
TO_GAMMA2 = {**R2, "r": "gamma2"}
BETA3 = ["alpha", "beta1", "beta2", "beta3", "gamma1", "gamma2"]
GAMMA2 = ["alpha", "beta1", "beta2", "gamma2", "beta3", "gamma1"]
ARMS = {"asis": (BETA3, R2), "beta3_rgamma2": (BETA3, TO_GAMMA2),
        "gamma2_r2": (GAMMA2, R2), "registered": (GAMMA2, TO_GAMMA2)}


def use(arm):
    order, chart = ARMS[arm]
    T.ORDER[:] = order
    U.CHARTS[F.CHART] = dict(chart)


def folder(arm): return "." if arm == "registered" else f"arms/{arm}"


def run(item):
    arm, L, seed = item
    use(arm)
    _, x = R.run(((X, L, PH, seed), folder(arm)))
    if "undecodable" not in x:
        x["desk"] = {"keep": list(T.KEEP), "cards": dict(V.N.cipher.CARD_WEIGHTS[False]), "chart": dict(V.N.TAB)}
        assert x["desk"]["keep"] == ARMS[arm][0][:4] and x["desk"]["chart"] == ARMS[arm][1], x["desk"]
    return item, x


def control(was):
    use("asis")
    job = (X, PH, 910, str(RES / "t581/B_seed910"), was)
    return R.control(job)[1]


def key(arm, L, seed): return f"{arm}_{L}_seed{seed}"


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    out = Path(sys.argv[5]).resolve(); stage = sys.argv[7]
    for arm in ARMS: (out / folder(arm)).mkdir(parents=True, exist_ok=True)
    R.setup(out)
    voy = {L: V.voynich(L) for L in "BA"} if stage == "score" else None
    jobs = [(a, L, s) for a in ("registered", "asis", "beta3_rgamma2", "gamma2_r2") for L in "BA" for s in SEEDS]

    if stage == "controls":
        was = json.loads((RES / "t581/verdict.json").read_text())["x050_h025_B_seed910"]["recovered"]
        pool = multiprocessing.get_context("spawn").Pool(1, R.setup, (out,))
        x = pool.apply(control, (was,))
        pool.close(); pool.join()
        ok = (all(x["identical"]) and x["recovered"] == was and was >= E.BAR
              and not (x["shared"] or x["edges_changed"] or x["over_cap"]))
        md = ["## T591 controls", "", "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.", "",
              f"1. T581 as is (keep beta3, chart r2), B seed 910, against `results/t581/B_seed910`: lines "
              f"{'byte-identical' if x['identical'][0] else 'DIFFER'}, layout {'byte-identical' if x['identical'][1] else 'DIFFERS'}; "
              f"reader {x['recovered']:.4%}, recorded {was:.4%}; shared {x['shared']}, edges changed {x['edges_changed']}, "
              f"over limit {x['over_cap']} ({'pass' if ok else 'FAIL'})."]
        (out / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
        R.save("controls.json", {"pass": ok, "control": x})
        if not ok: sys.exit("control-failed")

    elif stage == "generate":
        assert R.load("controls.json")["pass"]
        res = R.load("runs.json") if (out / "runs.json").exists() else {}
        pool = multiprocessing.get_context("spawn").Pool(2, R.setup, (out,))
        for item, x in pool.imap_unordered(run, [j for j in jobs if key(*j) not in res], 1):
            res[key(*item)] = x
            R.save("runs.json", dict(sorted(res.items())))
            print(len(res), "/", len(jobs), key(*item), x.get("undecodable") or (round(x["recovered"], 4), x["desk"]["cards"]), flush=True)
        pool.close(); pool.join()
        low = sorted(n for n, x in res.items() if not E.sound(x))
        undec = sorted(n for n, x in res.items() if "undecodable" in x)
        read = min(x["recovered"] for x in res.values() if "recovered" in x)
        line = (f"2 and 3. Reader on the {len(res) - len(undec)} texts written: lowest {read:.4%}; under 98.5%, shared spelling, "
                f"changed edge or word over the limit: {', '.join(low) or 'none'}. Undecodable: {', '.join(undec) or 'none'} "
                f"({'FAIL' if low else 'pass'}).")
        with open(out / "controls.md", "a") as fh: fh.write(line + "\n")
        print(line)
        if low: sys.exit("control-failed")

    elif stage == "score":
        res = R.load("runs.json")
        assert R.load("controls.json")["pass"] and len(res) == len(jobs) and all(map(E.sound, res.values()))
        med = statistics.median
        for n, x in res.items():
            if "undecodable" not in x: x["misses"] = V.T448.misses(x["t448"], voy[n.split("_seed")[0][-1]]["t448"])
        arms = {}
        for a in ARMS:
            for L in "BA":
                xs = [y for y in (res[key(a, L, s)] for s in SEEDS) if "undecodable" not in y]
                if not xs: arms[f"{a}|{L}"] = {"n": 0}; continue
                arms[f"{a}|{L}"] = {
                    "n": len(xs), "edge_excess": med(y["gates"]["edge"] for y in xs),
                    "edge_in": sum("edge" not in y["misses"] for y in xs), "R_in": sum("R" not in y["misses"] for y in xs),
                    "edge_mi": med(y["t448"]["edge"] for y in xs), "R": med(y["t448"]["R"] for y in xs),
                    "types": med(y["t448"]["types"] for y in xs), "singletons": med(y["gates"]["single"] for y in xs),
                    "CV": med(y["t448"]["CV"] for y in xs), "split": med(y["split"] for y in xs),
                    "h2c": med(y["gates"]["h2c"] for y in xs), "h2g": med(y["gates"]["h2g"] for y in xs),
                    "near": med(y["near"] for y in xs), "misses": med(len(y["misses"]) for y in xs),
                    "reader": min(y["recovered"] for y in xs)}
        holds = {}
        for L in "BA":
            c, v = arms[f"registered|{L}"], voy[L]
            off = lambda got, want: abs(got - want) / want
            holds[L] = {"all_seeds": c["n"] == 5} if not c["n"] else {
                "all_seeds": c["n"] == 5, "edge": c["edge_in"] >= 4, "R": c["R_in"] >= 4,
                "types": off(c["types"], v["t448"]["types"]) <= .10,
                "singletons": off(c["singletons"], v["gates"]["single"]) <= .10,
                "split": off(c["split"], v["split"]) <= .25, "misses": c["misses"] <= {"B": 1, "A": 2}[L]}
        a_edge_missed = sum("edge" in res[key("registered", "A", s)].get("misses", []) for s in SEEDS)
        b_types_off = abs(arms["registered|B"]["types"] / voy["B"]["t448"]["types"] - 1)
        refuted = a_edge_missed >= 4 or b_types_off > .25
        favored = all(len(h) == 7 and all(h.values()) for h in holds.values())
        verdict = "refuted" if refuted else "favored" if favored else "undecided"
        R.save("t591.json", {"voynich": voy, "arms": arms, "holds": holds, "a_edge_missed": a_edge_missed,
                             "b_types_off": b_types_off, "verdict": verdict,
                             "misses": {n: x.get("misses") for n, x in sorted(res.items())}})
        print("verdict:", verdict, holds, "A edge missed", a_edge_missed, "B types off", round(b_types_off, 3))
        for n, c in arms.items(): print(n, c)
