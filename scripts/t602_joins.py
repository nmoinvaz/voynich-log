"""T602: T595's scribes with fewer tables (T565) and dropped spaces (T598). Plan: results/t602/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t602_joins.py REPO BIBLES WORK DL OUTDIR SLOTDL A|B controls|grid|verdict"""
import json, os, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t598_dropped_space as J  # noqa: E402

Q = J.Q
KS, DS, FIT, SEEDS = {"A": (6, 5, 4), "B": (4, 3)}, (.04, .08, .16), range(480, 483), range(1000, 1005)


def desk(L, work):
    """T595's scribe for the section, taking the number of tables on his desk."""
    if L == "A":
        import t565_fewer_tables as T
        T.setup()
        T.C.setup = lambda: None  # already run; T595's desk would run it again
        make, V, dump, layout = Q.desk_a(work)

        def at(k, seed):
            T.desk(k)
            return make(L, seed)
    else:
        make, V, dump, layout = Q.desk_b(work)
        import t579_tables_lift_cap as E
        T = E.T

        def at(k, seed):
            E.TABLES = k
            return make(L, seed)

    def scribe(k, seed):
        T_, recovered, extra = at(k, seed)
        assert T.KEEP == T.ORDER[:k]
        return T_, {"recovered": recovered, "tables": list(T.KEEP), "cards": T.D.deck("fixed", 2), **extra}

    return scribe, V, dump, layout


def dropped(T, d, L, seed):
    out, pieces = J.drop(T, d, L, seed)
    assert J.split_back(out, pieces) == T
    return out, J.boundaries(T) - J.boundaries(out)


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    out, L, stage = Path(sys.argv[5]).resolve(), sys.argv[7], sys.argv[8]
    for f in ("work", "grid"): (out / f).mkdir(parents=True, exist_ok=True)
    scribe, V, dump, layout = desk(L, out / "work")

    if stage == "controls":
        k, seed = {"A": 6, "B": 4}[L], 980
        ref = f"t595/{L}_seed{seed}"
        T, x = scribe(k, seed)
        D, n = dropped(T, 0, L, seed)
        x.update(k=k, reference=ref, identical=[dump(D) == (Q.RES / f"{ref}.lines.jsonl").read_text(),
                                                layout(D) == (Q.RES / f"{ref}.layout.json").read_text()], joins=n)
        x["pass"] = all(x["identical"]) and Q.sound(x)
        (out / f"control_{L}.json").write_text(json.dumps(x, indent=1) + "\n")
        print(L, x["identical"], x["recovered"], x["pass"])
        if not x["pass"]: sys.exit("control-failed")

    else:
        assert all(json.loads((out / f"control_{s}.json").read_text())["pass"] for s in "AB")
        voy = V.voynich(L)
        words = V.SC.words(V.SC.structure(L))
        voy["mean_len"] = sum(map(len, words)) / len(words)
        runs = {"voynich": voy}
        if stage == "grid": cells = [(k, (0, *DS)) for k in KS[L]]
        else:
            k, d = json.loads((out / "fit.json").read_text())["chosen"][L]
            cells = [(k, (0, d))]
        for k, ds in cells:
            for seed in FIT if stage == "grid" else SEEDS:
                try: T, x = scribe(k, seed)
                except (RuntimeError, ValueError) as e: T, x = None, {"undecodable": str(e)}
                for d in ds:
                    key = f"k{k}_d{round(d * 1000):03d}_seed{seed}"
                    if T is None: runs[key] = {**x, "k": k, "d": d, "seed": seed}
                    else:
                        D, n = dropped(T, d, L, seed)
                        if not d: stem = out / "work" / f"{L}_{key}"
                        elif stage == "grid": stem = out / "grid" / f"{L}_{key}"
                        else: stem = out / f"{L}_seed{seed}"
                        Path(f"{stem}.lines.jsonl").write_text(dump(D)); Path(f"{stem}.layout.json").write_text(layout(D))
                        words = V.SC.words(D)
                        runs[key] = {**V.measure(D, L), "k": k, "d": d, "seed": seed, "file": str(stem.relative_to(out)),
                                     "joins": n, "boundaries": J.boundaries(T), "mean_len": sum(map(len, words)) / len(words), **x}
                    (out / f"runs_{stage}_{L}.json").write_text(json.dumps(runs, indent=1) + "\n")
                    y = runs[key]
                    print(key, y.get("undecodable") or (round(y["recovered"], 4), round(y["gates"]["edge"], 3),
                          round(y["t448"]["types"]), round(y["gates"]["single"], 3), round(y["split"], 3), n), flush=True)
                    if T is not None and not Q.sound(y): sys.exit(f"control-failed: {key}")
