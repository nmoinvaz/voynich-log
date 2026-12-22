"""T608: T595's scribes write a few short words straight onto the next one. Plan: results/t608/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t608_short_joins.py REPO BIBLES WORK DL OUTDIR SLOTDL A|B controls|grid|verdict"""
import heapq, json, os, random, sys
from collections import Counter
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t598_dropped_space as S  # noqa: E402

Q = S.Q
CELLS = [(J, j) for J in (3, 6, 10) for j in (.1, .2, .4)]
FIT, SEEDS = range(480, 483), range(1020, 1025)


def join(T, J, j, L, seed):
    """T598's drop, taken only after a word among the J commonest short words written so far.
    Also returns every word's piece lengths and the number of joins after each such word."""
    rnd = random.Random(f"join 608 {L} {seed}")
    count, first, after = Counter(), {}, Counter()
    out, pieces, prev = [], [], None
    for pg in T:
        out.append([]); pieces.append([])
        for para in pg:
            out[-1].append([]); pieces[-1].append([])
            for ln in para:
                line, cut = [], []
                for w in ln:
                    if line and rnd.random() < j and prev[1]:
                        line[-1] = line[-1] + w; cut[-1].append(len(w)); after[prev[0]] += 1
                    else: line.append(w); cut.append([len(w)])
                    w_ = tuple(w)
                    if len(w_) <= 2: count[w_] += 1; first.setdefault(w_, len(first))
                    top = len(w_) <= 2 and w_ in heapq.nsmallest(J, count, key=lambda x: (-count[x], first[x]))
                    prev = (w_, top)
                out[-1][-1].append(line); pieces[-1][-1].append(cut)
    return out, pieces, after


def joined(T, J, j, L, seed):
    out, pieces, after = join(T, J, j, L, seed)
    assert S.split_back(out, pieces) == T
    n = S.boundaries(T) - S.boundaries(out)
    assert n == sum(after.values())
    return out, n, after


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    out, L, stage = Path(sys.argv[5]).resolve(), sys.argv[7], sys.argv[8]
    for f in ("work", "grid"): (out / f).mkdir(parents=True, exist_ok=True)
    make, V, dump, layout = {"A": Q.desk_a, "B": Q.desk_b}[L](out / "work")

    def scribe(seed):
        T, recovered, extra = make(L, seed)
        return T, {"recovered": recovered, **extra}

    if stage == "controls":
        seed = 980
        ref = f"t595/{L}_seed{seed}"
        T, x = scribe(seed)
        D, n, _ = joined(T, 10, 0, L, seed)
        x.update(reference=ref, identical=[dump(D) == (Q.RES / f"{ref}.lines.jsonl").read_text(),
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
        cells = CELLS if stage == "grid" else [tuple(json.loads((out / "fit.json").read_text())["chosen"][L])]
        for seed in FIT if stage == "grid" else SEEDS:
            try: T, x = scribe(seed)
            except (RuntimeError, ValueError) as e: T, x = None, {"undecodable": str(e)}
            for J, j in [(cells[0][0], 0), *cells]:
                key = f"J{J if j else 0}_j{round(j * 100):02d}_seed{seed}"
                if T is None:
                    runs[key] = {**x, "J": J, "j": j, "seed": seed}
                else:
                    D, n, after = joined(T, J, j, L, seed)
                    if not j: stem = out / "work" / f"{L}_{key}"
                    elif stage == "grid": stem = out / "grid" / f"{L}_{key}"
                    else: stem = out / f"{L}_seed{seed}"
                    Path(f"{stem}.lines.jsonl").write_text(dump(D)); Path(f"{stem}.layout.json").write_text(layout(D))
                    words = V.SC.words(D)
                    runs[key] = {**V.measure(D, L), "J": J, "j": j, "seed": seed, "file": str(stem.relative_to(out)),
                                 "joins": n, "boundaries": S.boundaries(T), "mean_len": sum(map(len, words)) / len(words),
                                 "after": {" ".join(w): c for w, c in after.most_common()}, **x}
                (out / f"runs_{stage}_{L}.json").write_text(json.dumps(runs, indent=1) + "\n")
                y = runs[key]
                print(key, y.get("undecodable") or (round(y["recovered"], 4), round(y["gates"]["edge"], 3),
                      round(y["t448"]["types"]), round(y["gates"]["single"], 3), round(y["split"], 3), n), flush=True)
                if T is not None and not Q.sound(y): sys.exit(f"control-failed: {key}")
