"""T550: T535's scribe over deck exponent s and run-together rate f. Plan: results/t550/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t550_budget.py REPO BIBLES WORK DL OUTDIR SLOTDL time|controls|grid|recover|verdict"""
import json, multiprocessing, os, statistics, sys, time
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t535_combined_edge as E  # noqa: E402
import gates  # noqa: E402

C, K = E.C, E.K
M, N, U, R, SC, S22, SLOT, T448 = E.M, E.N, E.U, E.R, E.SC, E.S22, E.SLOT, E.T448
S_GRID, F_GRID = (2, 2.5, 3, 3.5), (.06, .1, .15, .2)
FIT, SEEDS, HIDDEN = range(480, 483), range(710, 715), (3, .15, 521)
H, RATE = E.CELL["h"], E.CELL["r"]
VOY = {}


def setup():
    C.setup(); K.T8.edits = K.edits; K.EDGE = True


def gen(s, f, L, seed):
    M.DESKS.clear(); M.DECK[L] = s
    return C.gen(L, H, RATE, f, seed)


def key(job): s, f, L, seed = job; return f"{L}_s{round(s * 10)}_f{round(f * 100):02d}_seed{seed}"


def measure(T, L):
    lines = N.flat(T)
    m = R.measure(T)
    return {"t448": m["t448"], "near": m["near"], "split": m["split"], "gates": C.D9.gate_measures(lines)}


def voynich(L):
    lines = N.flat(U.V[L])
    m = R.measure(U.V[L])
    slot = SLOT.score(SC.words(SC.structure(L)))
    return {"t448": m["t448"], "near": m["near"], "split": C.joins(SC.words(U.V[L]))[1], "gates": C.D9.gate_measures(lines),
            "tok_R": slot["tok_R"], "typ_R": slot["typ_R"]}


def run(job):
    (s, f, L, seed), folder = job
    t0 = time.time()
    try: T, truth = gen(s, f, L, seed)
    except RuntimeError as e: return job[0], {"undecodable": str(e)}
    ds = M.desks("revise", L, RATE, seed)[0]
    stem = OUT / folder / (key(job[0]) if folder == "grid" else f"{L}_seed{seed}")
    Path(f"{stem}.lines.jsonl").write_text(C.F.dump(T)); Path(f"{stem}.layout.json").write_text(S22.layout(T))
    rec = M.recover(T, truth, L, ds)
    x = measure(T, L)
    slot = SLOT.score(SC.words(T)[:len(SC.words(SC.structure(L)))])
    x.update(recovered=rec, shared=S22.shared(ds), tok_R=slot["tok_R"], typ_R=slot["typ_R"],
             edges_changed=sum(K.ends(g) != K.ends(M.BASE[c]) for d in ds for c, g in d.G.items()), seconds=round(time.time() - t0))
    return job[0], x


def pooled(jobs, folder, out):
    (OUT / folder).mkdir(exist_ok=True)
    res = {}
    pool = multiprocessing.get_context("fork").Pool(2)
    for job, x in pool.imap_unordered(run, [(j, folder) for j in jobs], 1):
        res[key(job)] = x
        out.write_text(json.dumps(dict(sorted(res.items())), indent=1) + "\n")
        print(len(res), "/", len(jobs), key(job), x.get("undecodable") or (round(x["recovered"], 4), x["seconds"], round(x["split"], 3),
              round(x["t448"]["types"]), round(x["gates"]["single"], 3), round(x["gates"]["edge"], 3)), flush=True)
    pool.close(); pool.join()
    return res


VOCAB = {"types": (lambda x: x["t448"]["types"], .25), "singletons": (lambda x: x["gates"]["single"], .10), "split": (lambda x: x["split"], .25)}


def fit(grid, target):
    """Cell medians against a target text's measures, and the cell the plan's rule picks."""
    med = statistics.median
    cells = {}
    for s in S_GRID:
        for f in F_GRID:
            xs = [grid[key((s, f, "B", i))] for i in FIT]
            if any("undecodable" in x for x in xs): cells[s, f] = {"eligible": False}; continue
            c = {"reader": min(x["recovered"] for x in xs), "misses": med(len(T448.misses(x["t448"], target["t448"])) for x in xs),
                 "edge": med(x["gates"]["edge"] for x in xs)}
            off = {}
            for name, (get, band) in VOCAB.items():
                c[name] = med(map(get, xs)); off[name] = abs(c[name] - get(target)) / abs(get(target))
            c["holds"] = [n for n, (_, band) in VOCAB.items() if off[n] <= band]
            c["distance"] = sum(off.values())
            c["gates"] = all(abs(c[k] - target["gates"][g]) <= .25 * abs(target["gates"][g])
                             for k, g in (("edge", "edge"), ("singletons", "single")))
            c["eligible"] = c["reader"] >= .99 and c["gates"]
            cells[s, f] = c
    elig = [k for k, c in cells.items() if c["eligible"]]
    best = min(elig, key=lambda k: (cells[k]["misses"], 3 - len(cells[k]["holds"]), cells[k]["distance"], k)) if elig else None
    return cells, best


def table(cells, best):
    out = ["| s | f | Reader, lowest | Misses | Types per 10k | Singletons | Split | Edge excess | Vocabulary held | Distance | Gates | Chosen |",
           "|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---|---|"]
    for (s, f), c in cells.items():
        out.append(f"| {s} | {f} | " + ("undecodable |" if "reader" not in c else
                   f"{c['reader']:.2%} | {c['misses']:g} | {c['types']:,.0f} | {c['singletons']:.1%} | {c['split']:.1%} | {c['edge']:+.3f} | "
                   f"{', '.join(c['holds']) or '-'} | {c['distance']:.3f} | {'pass' if c['gates'] else 'fail'} | {'yes' if (s, f) == best else ''} |"))
    return out


def load(name): return json.loads((OUT / name).read_text())
def save(name, x): (OUT / name).write_text(json.dumps(x, indent=1) + "\n")
def flat(cells): return {f"{s}|{f}": c for (s, f), c in cells.items()}


def say(name, *lines):
    with open(OUT / name, "a") as fh: fh.write("\n".join(lines) + "\n")
    print("\n".join(lines), flush=True)


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    setup()
    OUT = U.OUT; OUT.mkdir(parents=True, exist_ok=True); RES = HERE.parent / "results"
    stage = sys.argv[7]
    grid_jobs = [(s, f, "B", i) for s in S_GRID for f in F_GRID for i in FIT]

    if stage == "time":  # a text T535 has already scored
        t0 = time.time(); T, truth = gen(2, .08, "B", 610); t1 = time.time()
        M.recover(T, truth, "B", M.desks("revise", "B", RATE, 610)[0]); t2 = time.time()
        measure(T, "B"); t3 = time.time()
        print(f"generate {t1 - t0:.0f}s, read {t2 - t1:.0f}s, measure {t3 - t2:.0f}s")

    elif stage == "controls":
        (OUT / "controls.md").unlink(missing_ok=True)
        T, truth = gen(2, .08, "B", 610)
        same = [C.F.dump(T) == (RES / "t535/B_seed610.lines.jsonl").read_text(), S22.layout(T) == (RES / "t535/B_seed610.layout.json").read_text()]
        rec = M.recover(T, truth, "B", M.desks("revise", "B", RATE, 610)[0])
        ok = all(same) and rec >= .99
        say("controls.md", "## T550 controls", "", "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.", "",
            f"1. s 2, f .08 against T535 B seed 610: lines {'byte-identical' if same[0] else 'DIFFER'}, layout {'byte-identical' if same[1] else 'DIFFERS'}.",
            f"2. Reader on that text: {rec:.2%} ({'pass' if rec >= .99 else 'FAIL'}).")
        save("controls.json", {"reproduced": same, "reader": rec, "pass": ok})
        if not ok: sys.exit("control-failed")

    elif stage == "grid":
        assert load("controls.json")["pass"]
        pooled(grid_jobs, "grid", OUT / "grid.json")

    elif stage == "recover":
        grid = load("grid.json")
        s, f, seed = HIDDEN
        target = pooled([(s, f, "B", seed)], "hidden", OUT / "hidden.json")[key((s, f, "B", seed))]
        cells, best = fit(grid, target)
        ok = best == (s, f)
        say("controls.md", f"3. Hidden setting: a text at s {s}, f {f}, seed {seed} (reader {target['recovered']:.2%}), fitted as if it were the manuscript. "
            f"The rule picks {'none' if best is None else f's {best[0]}, f {best[1]}'} ({'pass' if ok else 'FAIL'}).", "", *table(cells, best))
        save("recover.json", {"hidden": HIDDEN, "picked": best, "pass": ok, "cells": flat(cells)})
        if not ok: sys.exit("control-failed")

    elif stage == "verdict":
        assert load("recover.json")["pass"]
        grid = load("grid.json")
        V = {L: voynich(L) for L in "BA"}
        cells, best = fit(grid, V["B"])
        all_three = [k for k, c in cells.items() if len(c.get("holds", [])) == 3]
        chosen = best
        if best is None:  # no cell passes the gates: fewest misses among readable cells, exploratory
            chosen = min((k for k, c in cells.items() if c.get("reader", 0) >= .99),
                         key=lambda k: (cells[k]["misses"], 3 - len(cells[k]["holds"]), cells[k]["distance"], k))
        res = {"voynich": V, "cells": flat(cells), "chosen": chosen, "passed_gates": best is not None, "all_three": all_three}
        save("t550.json", res)
        jobs = [(*chosen, L, i) for L in "BA" for i in SEEDS]
        ver = pooled(jobs, ".", OUT / "verdict.json")
        med, out, ok = statistics.median, {}, True
        for L in "BA":
            xs = [ver[key((*chosen, L, i))] for i in SEEDS]
            if any("undecodable" in x for x in xs): ok = False; out[L] = {"undecodable": True}; continue
            c = {name: med(map(get, xs)) for name, (get, _) in VOCAB.items()}
            c["holds"] = [n for n, (get, band) in VOCAB.items() if abs(c[n] - get(V[L])) <= band * abs(get(V[L]))]
            c["misses"] = med(len(T448.misses(x["t448"], V[L]["t448"])) for x in xs)
            c["reader"] = min(x["recovered"] for x in xs)
            out[L] = c
            ok &= len(c["holds"]) == 3 and c["misses"] <= 2 and c["reader"] >= .99
        res["medians"] = out
        low = any("undecodable" in x or x["recovered"] < .99 for x in ver.values())
        res["verdict"] = "control-failed" if low else "refuted" if not all_three else "favored" if ok and best is not None else "undecided"
        save("t550.json", res)
        print("verdict:", res["verdict"], out, flush=True)
