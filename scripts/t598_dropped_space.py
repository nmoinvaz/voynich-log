"""T598: T595's two scribes now and then leave out a space. Plan: results/t598/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t598_dropped_space.py REPO BIBLES WORK DL OUTDIR SLOTDL A|B controls|grid|verdict"""
import json, os, random, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t595_two_scribes as Q  # noqa: E402

GRID, FIT, SEEDS = (0, .01, .02, .04, .08), range(480, 483), range(990, 995)


def drop(T, d, L, seed):
    """Join each word to the one before it on the line with chance d; also return every word's piece lengths."""
    rnd = random.Random(f"drop 598 {L} {seed}")
    out, pieces = [], []
    for pg in T:
        out.append([]); pieces.append([])
        for para in pg:
            out[-1].append([]); pieces[-1].append([])
            for ln in para:
                line, cut = [], []
                for w in ln:
                    if line and rnd.random() < d: line[-1] = line[-1] + w; cut[-1].append(len(w))
                    else: line.append(w); cut.append([len(w)])
                out[-1][-1].append(line); pieces[-1][-1].append(cut)
    return out, pieces


def split_back(T, pieces):
    def cut(w, sizes):
        i = 0
        for n in sizes: yield w[i:i + n]; i += n
        assert i == len(w)
    return [[[[x for w, c in zip(ln, cl) for x in cut(w, c)] for ln, cl in zip(para, pa)] for para, pa in zip(pg, pp)]
            for pg, pp in zip(T, pieces)]


def boundaries(T): return sum(len(ln) - 1 for pg in T for para in pg for ln in para if ln)


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    out, L, stage = Path(sys.argv[5]).resolve(), sys.argv[7], sys.argv[8]
    for f in ("work", "grid"): (out / f).mkdir(parents=True, exist_ok=True)
    make, V, dump, layout = {"A": Q.desk_a, "B": Q.desk_b}[L](out / "work")

    def scribe(seed):
        """T595's text and reading; the reader is handed the text cut at the true boundaries."""
        T, recovered, extra = make(L, seed)
        return T, {"recovered": recovered, **extra}

    def dropped(T, d, seed):
        J, pieces = drop(T, d, L, seed)
        assert split_back(J, pieces) == T
        return J, boundaries(T) - boundaries(J)

    if stage == "controls":
        _, seed, _ = Q.CONTROL[L]
        seed = 980
        ref = f"t595/{L}_seed{seed}"
        T, x = scribe(seed)
        J, n = dropped(T, 0, seed)
        x.update(reference=ref, identical=[dump(J) == (Q.RES / f"{ref}.lines.jsonl").read_text(),
                                           layout(J) == (Q.RES / f"{ref}.layout.json").read_text()], joins=n)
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
        ds = GRID if stage == "grid" else (0, json.loads((out / "fit.json").read_text())["chosen"])
        for seed in FIT if stage == "grid" else SEEDS:
            T, x = scribe(seed)
            for d in ds:
                J, n = dropped(T, d, seed)
                key = f"d{round(d * 1000):03d}_seed{seed}"
                if stage == "grid": stem = out / "grid" / f"{L}_{key}"
                elif d: stem = out / f"{L}_seed{seed}"
                else: stem = out / "work" / f"{L}_d000_seed{seed}"
                Path(f"{stem}.lines.jsonl").write_text(dump(J)); Path(f"{stem}.layout.json").write_text(layout(J))
                words = V.SC.words(J)
                runs[key] = {**V.measure(J, L), "d": d, "seed": seed, "file": str(stem.relative_to(out)), "joins": n,
                             "boundaries": boundaries(T), "mean_len": sum(map(len, words)) / len(words), **x}
                (out / f"runs_{stage}_{L}.json").write_text(json.dumps(runs, indent=1) + "\n")
                y = runs[key]
                print(key, round(y["recovered"], 4), round(y["gates"]["edge"], 3), round(y["t448"]["types"]),
                      round(y["gates"]["single"], 3), round(y["split"], 3), n, flush=True)
