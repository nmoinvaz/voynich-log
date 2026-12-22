"""T595: T535's scribe writes section A, T581's writes section B. Plan: results/t595/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t595_two_scribes.py REPO BIBLES WORK DL OUTDIR SLOTDL A|B controls|write"""
import json, os, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

RES = HERE.parent / "results"
SEEDS, BAR = range(980, 985), .985
CONTROL = {"A": ("A", 610, "t535/A_seed610"), "B": ("B", 910, "t581/B_seed910")}
ARMS = {"A": ("A", "A_gamma2"), "B": ("B",)}
X, PH = .5, .025  # T581's cell


def desk_a(out):
    """T585's arms: T535's scribe with the chart as registered, or with r naming gamma2."""
    import t585_predict_mi as P
    V, E, M, U = P.V, P.E, P.M, P.U
    V.setup()

    def make(arm, seed):
        U.CHARTS[P.F.CHART] = P.chart("r_gamma2" if arm == "A_gamma2" else "r2")
        T, truth = E.generate(("full", "A", seed))[0]
        ds = M.desks("revise", "A", E.CELL["r"], seed)[0]
        extra = {"shared": P.S22.shared(ds), "edges_changed": sum(V.K.ends(s) != V.K.ends(M.BASE[c]) for d in ds for c, s in d.G.items())}
        return T, M.recover(T, truth, "A", ds), extra

    return make, V, P.F.dump, P.S22.layout


def desk_b(out):
    import t581_runon_less_lift as T81
    R, E, V, F = T81.R, T81.E, T81.V, T81.F
    R.setup(out)

    def make(arm, seed):
        T, truth = R.make(X, "B", PH, seed)
        pen = {**R.W.COUNT, "half_units": {str(a): b for a, b in sorted(E.HALF.items())}}
        ds = R.M.desks("revise", "B", E.RATE, seed)[0]
        job = ("t572", 3, "B", PH, seed)
        extra = E.checks(job, ds)
        return T, E.read(T, truth, job, ds), {**extra, "pen": pen}

    return make, V, F.dump, R.S22.layout


def sound(x): return x["recovered"] >= BAR and not (x["shared"] or x["edges_changed"] or x.get("over_cap"))


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    out, L, stage = Path(sys.argv[5]).resolve(), sys.argv[7], sys.argv[8]
    (out / "arms").mkdir(parents=True, exist_ok=True)
    make, V, dump, layout = {"A": desk_a, "B": desk_b}[L](out)

    if stage == "controls":
        arm, seed, ref = CONTROL[L]
        T, recovered, extra = make(arm, seed)
        x = {"reference": ref, "identical": [dump(T) == (RES / f"{ref}.lines.jsonl").read_text(),
                                             layout(T) == (RES / f"{ref}.layout.json").read_text()], "recovered": recovered, **extra}
        x["pass"] = all(x["identical"]) and sound(x)
        (out / f"control_{L}.json").write_text(json.dumps(x, indent=1) + "\n")
        print(L, x["identical"], recovered, x["pass"])
        if not x["pass"]: sys.exit("control-failed")

    elif stage == "write":
        assert all(json.loads((out / f"control_{s}.json").read_text())["pass"] for s in "AB")
        runs = {"voynich": V.voynich(L)}
        words = V.SC.words(V.SC.structure(L))
        runs["voynich"]["mean_len"] = sum(map(len, words)) / len(words)
        for arm in ARMS[L]:
            for seed in SEEDS:
                key = f"{arm}_seed{seed}"
                try: T, recovered, extra = make(arm, seed)
                except (RuntimeError, ValueError) as e: runs[key] = {"undecodable": str(e)}
                else:
                    stem = out / f"{L}_seed{seed}" if arm == L else out / "arms" / key
                    Path(f"{stem}.lines.jsonl").write_text(dump(T)); Path(f"{stem}.layout.json").write_text(layout(T))
                    words = V.SC.words(T)
                    runs[key] = {**V.measure(T, L), "mean_len": sum(map(len, words)) / len(words), "recovered": recovered, **extra}
                (out / f"runs_{L}.json").write_text(json.dumps(runs, indent=1) + "\n")
                x = runs[key]
                print(key, x.get("undecodable") or (round(x["recovered"], 4), round(x["gates"]["edge"], 3), round(x["t448"]["types"]),
                      round(x["gates"]["single"], 3), round(x["split"], 3)), flush=True)
