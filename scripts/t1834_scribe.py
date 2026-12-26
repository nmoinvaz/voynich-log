"""T1834: T535's scribe over tables on the desk n and run-together rate f. Plan: results/t1834/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t1834_scribe.py REPO BIBLES WORK DL OUTDIR SLOTDL control|hashseeds|fit|heldout"""
import collections, hashlib, json, math, multiprocessing, os, random, shutil, statistics, subprocess, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t565_fewer_tables as T  # noqa: E402

E, C, K = T.E, T.C, T.K
M, N, U, R, SC, S22, T448 = T.M, T.N, T.U, T.R, T.SC, T.S22, T.T448
N_GRID, F_GRID = (4, 5, 6), (.04, .08, .12, .16)
FIT, SEEDS = range(690, 693), range(700, 705)
T535 = (6, .08)
RES = HERE.parent / "results"


def setup():
    global OUT, WORK
    T.setup()
    OUT, WORK = U.OUT, Path(sys.argv[3]).resolve()
    OUT.mkdir(parents=True, exist_ok=True)
    for L in "AB": E.VOY[L] = {"words": SC.words(SC.structure(L))}
    for L in "AB":
        slot = E.SLOT.score(E.VOY[L]["words"])
        m = R.measure(U.V[L])
        E.VOY[L].update(t448=m["t448"], near=m["near"], split=C.joins(SC.words(U.V[L]))[1],
                        gates=C.D9.gate_measures(N.flat(U.V[L])), tok_R=slot["tok_R"], typ_R=slot["typ_R"])


def voynich(L): return {k: v for k, v in E.VOY[L].items() if k != "words"}


def put(n, f):
    T.desk(n)
    E.CELL["f"] = f
    E.OUT = WORK / f"n{n}_f{round(f * 100):02d}"
    E.OUT.mkdir(parents=True, exist_ok=True)


def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()


LAST = []
GENERATE = E.generate


def kept(job, edge=True):
    LAST[:] = [GENERATE(job, edge)]
    return LAST[0]


E.generate = kept


def score_text(job):
    """One text written and scored by T535's own write and score."""
    n, f, L, seed = job
    put(n, f)
    j = ("full", L, seed)
    try:
        _, w = E.write(j)
        if "undecodable" in w: return job, w
        _, x = E.score(j)
    except (RuntimeError, ValueError) as e: return job, {"undecodable": str(e)}
    p = E.path(j)
    text = LAST[0][0][0]
    ds = M.desks("revise", L, E.CELL["r"], seed)[0]
    assert all(set(c.split("_")[1] for c in d.G) == set(T.ORDER[:n]) for d in ds)
    x.update(w, split_full=C.joins(SC.words(text))[1],
             lines_sha256=sha(f"{p}.lines.jsonl"), layout_sha256=sha(f"{p}.layout.json"))
    return job, x


def key(job): n, f, L, seed = job; return f"{L}_n{n}_f{round(f * 100):02d}_seed{seed}"


def dump(name, x): (OUT / name).write_text(json.dumps(x, indent=1, sort_keys=True) + "\n")


def pooled(jobs):
    """Each text in a fresh fork, so no cache passes from one cell to the next."""
    res = {}
    with multiprocessing.get_context("fork").Pool(2, maxtasksperchild=1) as pool:
        for job, x in pool.imap_unordered(score_text, jobs, 1):
            res[key(job)] = x
            print(len(res), "/", len(jobs), key(job), x.get("undecodable") or (round(x["recovered"], 4), len(x["misses"]), x["misses"],
                  round(x["t448"]["types"]), round(x["split_full"], 3), round(x["gates"]["single"], 3)), flush=True)
    return res


def wrong_key(job):
    """B text read with each quire's spellings dealt at random over the codes of the same role."""
    n, f, L, seed = job
    put(n, f)
    text, truth = E.generate(("full", L, seed))[0]
    ds = M.desks("revise", L, E.CELL["r"], seed)[0]
    rnd, made, wrong = random.Random(1834), {}, []
    for d in ds:
        if id(d) not in made:
            tab = dict(d.G)
            for role in M.ROLES:
                codes = [c for c in tab if M.column(c) == role]
                spellings = [tab[c] for c in codes]
                rnd.shuffle(spellings)
                tab.update(zip(codes, spellings))
            made[id(d)] = M.Desk(tab)
        wrong.append(made[id(d)])
    return M.recover(text, truth, L, wrong)


def against_t535(x):
    """Which of T535's committed B seed 610 files and values the run reproduces."""
    old = json.loads((RES / "t535/t535.json").read_text())
    want = old["runs"]["full|B|610"]
    got = json.loads(json.dumps(x))
    p = WORK / "n6_f08/B_seed610"
    same = {ext: Path(f"{p}.{ext}").read_bytes() == (RES / f"t535/B_seed610.{ext}").read_bytes() for ext in ("lines.jsonl", "layout.json")}
    fields = {k: got.get(k) == want[k] for k in sorted(want)}
    voy = {k: json.loads(json.dumps(voynich("B")[k])) == v for k, v in old["voynich"]["B"].items()}
    return same, fields, voy


def js_over_set(a, b):
    """t156_161.js as it was before commit 7977b73d: summed in set order."""
    na, nb = sum(a.values()), sum(b.values()); d = 0
    for k in set(a) | set(b):
        p, q = a[k] / na, b[k] / nb; m = (p + q) / 2
        d += (p * math.log2(p / m) if p else 0) + (q * math.log2(q / m) if q else 0)
    return d / 2


def old_sum():
    """B seed 610 against T535 under the page-distance sum T535 used. Run in its own fork: it patches drift."""
    SC.drift.__globals__["js"] = js_over_set
    E.VOY["B"]["t448"] = R.measure(U.V["B"])["t448"]
    _, x = score_text((*T535, "B", 610))
    return against_t535(x)


def control():
    n, f = T535
    job = (n, f, "B", 610)
    with multiprocessing.get_context("fork").Pool(1, maxtasksperchild=1) as pool:
        same, fields, voy = pool.apply(old_sum)
        x = pool.apply(score_text, (job,))[1]
        wrong = pool.apply(wrong_key, (job,))
    old = json.loads((RES / "t535/t535.json").read_text())
    want = old["runs"]["full|B|610"]
    got = json.loads(json.dumps(x))
    moved = {f"text {k}": [want["t448"][k], got["t448"][k]] for k in want["t448"] if want["t448"][k] != got["t448"][k]}
    moved |= {k: [want[k], got[k]] for k in want if k != "t448" and want[k] != got[k]}
    out = {"files": same, "fields": fields, "voynich_B": voy, "positive": all(same.values()) and all(fields.values()) and all(voy.values()),
           "moved_under_current_code": moved, "split_is_full_section": x["split"] == x["split_full"],
           "wrong_key_reader": wrong, "negative": wrong < .5, "text": x}
    dump("control.json", out)
    print(json.dumps({k: v for k, v in out.items() if k != "text"}, indent=1))
    sys.exit(0 if out["positive"] and out["negative"] else 1)


def hashtext():
    """One text written and scored under the caller's PYTHONHASHSEED."""
    with multiprocessing.get_context("fork").Pool(1, maxtasksperchild=1) as pool:
        x = pool.apply(score_text, ((*T535, "B", 610),))[1]
    print(json.dumps({"text": x, "voynich_B": voynich("B")}))


def hashseeds():
    want = {"text": json.loads((OUT / "control.json").read_text())["text"], "voynich_B": json.loads(json.dumps(voynich("B")))}
    res = {}
    for k in "1234":
        work = WORK / f"hash{k}"
        args = [*sys.argv[1:3], str(work), *sys.argv[4:7], "hashtext"]
        r = subprocess.run([sys.executable, "-P", "-s", "-B", __file__, *args], env=os.environ | {"PYTHONHASHSEED": k},
                           capture_output=True, text=True, check=True)
        got = json.loads(r.stdout.splitlines()[-1])
        res[k] = got == want
        print("PYTHONHASHSEED", k, "identical" if res[k] else "DIFFERS", flush=True)
    dump("hashseeds.json", res)


def outside(x, v, width): return max(0, abs(x - v) - width) / v


def cells(grid):
    med = statistics.median
    v, sv = E.VOY["B"]["t448"]["types"], E.VOY["B"]["split"]
    out = {}
    for n in N_GRID:
        for f in F_GRID:
            xs = [grid[key((n, f, "B", s))] for s in FIT]
            c = {"n": n, "f": f, "eligible": False}
            out[f"n{n}_f{round(f * 100):02d}"] = c
            if any("undecodable" in x for x in xs): continue
            c.update(reader=min(x["recovered"] for x in xs), shared=max(x["shared"] for x in xs),
                     edges_changed=max(x["edges_changed"] for x in xs), misses=med(len(x["misses"]) for x in xs),
                     missed=sorted(collections.Counter(t for x in xs for t in x["misses"]).items()),
                     types=med(x["t448"]["types"] for x in xs), split=med(x["split_full"] for x in xs),
                     singletons=med(x["gates"]["single"] for x in xs), h2=med(x["gates"]["h2c"] for x in xs),
                     edge=med(x["gates"]["edge"] for x in xs), R=med(x["t448"]["R"] for x in xs),
                     wordmi=med(x["t448"]["wordmi"] for x in xs))
            c["outside"] = outside(c["types"], v, max(.25 * v, SC.FLOOR["types"])) + outside(c["split"], sv, .25 * sv)
            c["off"] = abs(c["types"] - v) / v + abs(c["split"] - sv) / sv
            c["eligible"] = c["reader"] >= .99 and not c["shared"] and not c["edges_changed"]
    return out


def rank(c): return c["misses"], c["outside"], c["off"], -c["n"], c["f"]


def pick(table, names): return min(names, key=lambda k: rank(table[k])) if names else None


def fit():
    jobs = [(n, f, "B", s) for n in N_GRID for f in F_GRID for s in FIT]
    grid = pooled(jobs)
    table = cells(grid)
    best = pick(table, [k for k, c in table.items() if c["eligible"]])
    unfiltered = pick(table, [k for k, c in table.items() if "misses" in c])
    dump("fit.json", {"voynich": {L: voynich(L) for L in "AB"}, "texts": grid, "cells": table, "chosen": best,
                      "chosen_without_eligibility": unfiltered})
    print("chosen", best, "without eligibility", unfiltered)


def heldout():
    fit_ = json.loads((OUT / "fit.json").read_text())
    c = fit_["cells"][fit_["chosen"]]
    chosen = (c["n"], c["f"])
    jobs = [(n, f, L, s) for n, f in sorted({chosen, T535}) for L in "BA" for s in SEEDS]
    res = pooled(jobs)
    dump("heldout.json", {"chosen": list(chosen), "t535": list(T535), "voynich": {L: voynich(L) for L in "AB"}, "texts": res})
    (OUT / "texts").mkdir(exist_ok=True)
    for n, f, L, s in jobs:
        if (n, f) != chosen: continue
        for ext in ("lines.jsonl", "layout.json"):
            shutil.copyfile(WORK / f"n{n}_f{round(f * 100):02d}/{L}_seed{s}.{ext}", OUT / f"texts/{L}_seed{s}.{ext}")


if __name__ == "__main__":
    stage = sys.argv[7]
    if stage != "hashtext": assert os.environ.get("PYTHONHASHSEED") == "0"
    assert not sys.flags.ignore_environment
    setup()
    {"control": control, "hashtext": hashtext, "hashseeds": hashseeds, "fit": fit, "heldout": heldout}[stage]()
