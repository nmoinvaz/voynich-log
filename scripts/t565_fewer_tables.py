"""T565: T535's scribe with only k of his six tables on the desk. Plan: results/t565/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t565_fewer_tables.py REPO BIBLES WORK DL OUTDIR SLOTDL controls|grid|recover|verdict|agrid"""
import json, math, multiprocessing, os, statistics, sys, time
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t550_budget as V  # noqa: E402

E, C, K = V.E, V.C, V.K
M, N, U, R, SC, S22, T448 = V.M, V.N, V.U, V.R, V.SC, V.S22, V.T448
F, D = R.F, R.D
K_GRID, FIT, SEEDS, HIDDEN = (6, 4, 3, 2), range(480, 483), range(800, 805), (3, 521)
H, RATE, JOIN = E.CELL["h"], E.CELL["r"], E.CELL["f"]
ORDER = list(D.ORDERS["fixed"])
KEEP = list(ORDER)
FULL = {}


def deal(order, s):
    """The 52 cards dealt over the tables on the desk, by T490's rule."""
    w = {t: D.BASE[t] * (i + 1) ** -s for i, t in enumerate(KEEP)}; tot = sum(w.values())
    q = {t: 52 * w[t] / tot for t in KEEP}; c = {t: max(1, math.floor(q[t] + 1e-9)) for t in KEEP}
    while sum(c.values()) < 52: c[max(KEEP, key=lambda t: q[t] - c[t])] += 1
    while sum(c.values()) > 52: c[min((t for t in KEEP if c[t] > 1), key=lambda t: q[t] - c[t])] -= 1
    return c


def setup():
    C.setup(); K.T8.edits = K.edits; K.EDGE = True
    FULL.update(M.BASE)
    assert list(N.TABLES) == ORDER and deal("fixed", 2) == D.deck("fixed", 2)
    D.deck = deal
    scribe = N.Scribe.__mro__[1]
    table, readings = scribe.table, R.readings

    def present(self, c, state, letter):
        t = table(self, c, state, letter)
        return t if t in KEEP else None  # the scribe draws a card instead

    def told(g, c, q):
        return readings(g, c, q if c is None or U.CHARTS[F.CHART][c] in KEEP else 0)

    scribe.table, R.readings = present, told


def desk(k):
    KEEP[:] = ORDER[:k]; N.TABLES[:] = KEEP
    M.BASE.clear(); M.BASE.update({c: s for c, s in FULL.items() if c.split("_")[1] in KEEP})
    M.DESKS.clear()


def gen(k, L, seed):
    desk(k)
    return C.gen(L, H, RATE, JOIN, seed)


def key(job): k, L, seed = job; return f"{L}_k{k}_seed{seed}"


def run(job):
    (k, L, seed), folder = job
    t0 = time.time()
    try: T, truth = gen(k, L, seed)
    except (RuntimeError, ValueError) as e: return job[0], {"undecodable": str(e)}
    ds = M.desks("revise", L, RATE, seed)[0]
    stem = OUT / folder / (f"{L}_seed{seed}" if folder == "." else key(job[0]))
    Path(f"{stem}.lines.jsonl").write_text(F.dump(T)); Path(f"{stem}.layout.json").write_text(S22.layout(T))
    rec = M.recover(T, truth, L, ds)
    x = V.measure(T, L)
    slot = V.SLOT.score(SC.words(T)[:len(SC.words(SC.structure(L)))])
    x.update(recovered=rec, shared=S22.shared(ds), tok_R=slot["tok_R"], typ_R=slot["typ_R"], cards=D.deck("fixed", 2),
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


def fit(grid, target):
    """Per-k medians against a target text's measures, and the k the plan's rule picks."""
    med = statistics.median
    cells = {}
    for k in K_GRID:
        xs = [grid[key((k, "B", i))] for i in FIT]
        if any("undecodable" in x for x in xs): cells[k] = {"eligible": False}; continue
        c = {"reader": min(x["recovered"] for x in xs), "misses": med(len(T448.misses(x["t448"], target["t448"])) for x in xs)}
        for name, (get, _) in V.VOCAB.items(): c[name] = med(map(get, xs))
        c["off"] = abs(c["types"] - target["t448"]["types"]) / target["t448"]["types"]
        c["eligible"] = c["reader"] >= .99 and c["off"] <= .25
        cells[k] = c
    elig = [k for k, c in cells.items() if c["eligible"]]
    best = min(elig, key=lambda k: (cells[k]["misses"], cells[k]["off"], -k)) if elig else None
    return cells, best


def table(cells, best):
    out = ["| k | Reader, lowest | Misses | Types per 10k | Types off | Singletons | Split | Eligible | Picked |",
           "|---:|---:|---:|---:|---:|---:|---:|---|---|"]
    for k, c in cells.items():
        out.append(f"| {k} | " + ("undecodable |" if "reader" not in c else
                   f"{c['reader']:.2%} | {c['misses']:g} | {c['types']:,.0f} | {c['off']:.1%} | {c['singletons']:.1%} | {c['split']:.1%} | "
                   f"{'yes' if c['eligible'] else 'no'} | {'yes' if k == best else ''} |"))
    return out


def load(name): return json.loads((OUT / name).read_text())
def save(name, x): (OUT / name).write_text(json.dumps(x, indent=1) + "\n")


def say(name, *lines):
    with open(OUT / name, "a") as fh: fh.write("\n".join(lines) + "\n")
    print("\n".join(lines), flush=True)


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    setup()
    OUT = U.OUT; OUT.mkdir(parents=True, exist_ok=True); RES = HERE.parent / "results"
    stage = sys.argv[7]

    if stage == "controls":
        (OUT / "controls.md").unlink(missing_ok=True)
        T, truth = gen(6, "B", 610)
        same = [F.dump(T) == (RES / "t535/B_seed610.lines.jsonl").read_text(), S22.layout(T) == (RES / "t535/B_seed610.layout.json").read_text()]
        rec = M.recover(T, truth, "B", M.desks("revise", "B", RATE, 610)[0])
        ok = all(same) and rec >= .99
        say("controls.md", "## T565 controls", "", "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.", "",
            f"1. k 6 against T535 B seed 610: lines {'byte-identical' if same[0] else 'DIFFER'}, layout {'byte-identical' if same[1] else 'DIFFERS'}.",
            f"2. Reader on that text: {rec:.2%} ({'pass' if rec >= .99 else 'FAIL'}).")
        save("controls.json", {"reproduced": same, "reader": rec, "pass": ok})
        if not ok: sys.exit("control-failed")

    elif stage == "grid":
        assert load("controls.json")["pass"]
        pooled([(k, "B", i) for k in K_GRID for i in FIT], "grid", OUT / "grid.json")

    elif stage == "recover":
        grid = load("grid.json")
        k, seed = HIDDEN
        target = pooled([(k, "B", seed)], "hidden", OUT / "hidden.json")[key((k, "B", seed))]
        cells, best = fit(grid, target)
        ok = best == k and target["recovered"] >= .99
        say("controls.md", f"3. Hidden setting: a text at k {k}, seed {seed} (reader {target['recovered']:.2%}), fitted as if it were the manuscript. "
            f"The rule picks {'none' if best is None else f'k {best}'} ({'pass' if ok else 'FAIL'}).", "", *table(cells, best))
        save("recover.json", {"hidden": HIDDEN, "picked": best, "pass": ok, "cells": cells})
        if not ok: sys.exit("control-failed")

    elif stage == "verdict":
        assert load("recover.json")["pass"]
        grid = load("grid.json")
        Voy = {L: V.voynich(L) for L in "BA"}
        cells, best = fit(grid, Voy["B"])
        res = {"voynich": Voy, "cells": cells, "chosen": best}
        if best is None:
            res["verdict"] = "refuted"; save("t565.json", res); print("verdict: refuted"); sys.exit()
        save("t565.json", res)
        ver = pooled([(best, L, i) for L in "BA" for i in SEEDS], ".", OUT / "verdict.json")
        med, out, ok, low = statistics.median, {}, True, False
        for L in "BA":
            xs = [ver[key((best, L, i))] for i in SEEDS]
            if any("undecodable" in x for x in xs): low = True; out[L] = {"undecodable": True}; continue
            c = {name: med(map(get, xs)) for name, (get, _) in V.VOCAB.items()}
            bands = {"types": .10, "singletons": .10, "split": .25}
            c["holds"] = [n for n, (get, _) in V.VOCAB.items() if abs(c[n] - get(Voy[L])) <= bands[n] * abs(get(Voy[L]))]
            c["misses"] = med(len(T448.misses(x["t448"], Voy[L]["t448"])) for x in xs)
            c["reader"] = min(x["recovered"] for x in xs)
            out[L] = c
            low |= c["reader"] < .99
            ok &= len(c["holds"]) == 3 and c["misses"] <= {"B": 2, "A": 3}[L]
        res["medians"] = out
        res["verdict"] = "control-failed" if low else "favored" if ok else "undecided"
        save("t565.json", res)
        print("verdict:", res["verdict"], out, flush=True)

    elif stage == "agrid":
        pooled([(k, "A", i) for k in K_GRID for i in FIT], "grid", OUT / "agrid.json")
