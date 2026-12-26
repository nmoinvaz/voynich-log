"""T1835: T1834's scribe at f .08 over tables n and chart strictness q. Plan: results/t1835/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t1835_scribe.py REPO BIBLES WORK DL OUTDIR SLOTDL control|hashseeds|fit|heldout"""
import collections, json, multiprocessing, os, shutil, statistics, subprocess, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t1834_scribe as S  # noqa: E402
import t489_fusion as F  # noqa: E402

f_RATE, READER_CAP = .08, .999
N_GRID, Q_GRID = (4, 5), (.7, .8, .9, 1.0)
FIT, SEEDS = S.FIT, S.SEEDS
T535 = (6, .7)
CONTROL, CHANGED = (*T535, "B", 700), (4, 1.0, "B", 690)
T1834 = HERE.parent / "results/t1834"


def setup():
    global BASE
    S.setup()
    BASE = S.WORK
    assert F is S.M.F and F.Q == {"A": .5, "B": .7}
    assert S.R is S.M.R and S.R.read_line.__globals__ is vars(S.R)
    told = S.R.readings
    S.R.readings = lambda g, c, q: told(g, c, min(q, READER_CAP))  # q 1 would take log(0)


def q_of(L, q): return q if L == "B" else round(q * 5 / 7, 12)


def put(q, L):
    F.Q[L] = q_of(L, q)
    S.WORK = BASE / f"q{round(q * 100):03d}"


def score_text(job):
    n, q, L, seed = job
    put(q, L)
    return job, S.score_text((n, f_RATE, L, seed))[1]


def wrong_key(job):
    n, q, L, seed = job
    put(q, L)
    return S.wrong_key((n, f_RATE, L, seed))


def key(job): n, q, L, seed = job; return f"{L}_n{n}_q{round(q * 100):03d}_seed{seed}"


def fresh(fn, job):
    """Run one job in its own fork, so no cache or setting passes to the next."""
    with multiprocessing.get_context("fork").Pool(1, maxtasksperchild=1) as pool: return pool.apply(fn, (job,))


def pooled(jobs):
    res = {}
    with multiprocessing.get_context("fork").Pool(2, maxtasksperchild=1) as pool:
        for job, x in pool.imap_unordered(score_text, jobs, 1):
            res[key(job)] = x
            print(len(res), "/", len(jobs), key(job), x.get("undecodable") or (round(x["recovered"], 4), x["misses"],
                  round(x["t448"]["types"]), round(x["split_full"], 3), round(x["t448"]["edge"], 3)), flush=True)
    return res


def plain(x): return json.loads(json.dumps(x))


def load(path): return json.loads(path.read_text())


def control():
    x = plain(fresh(score_text, CONTROL)[1])
    old = load(T1834 / "heldout.json")
    want = old["texts"]["B_n6_f08_seed700"]
    fields = {k: k in x and k in want and x[k] == want[k] for k in sorted(x.keys() | want.keys())}
    voy = plain(S.voynich("B")) == old["voynich"]["B"]
    wrong = {key(j): fresh(wrong_key, j) for j in (CONTROL, CHANGED)}
    lever = {key(j): fresh(score_text, j)[1]["lines_sha256"] for j in ((6, .7, "B", 690), (6, 1.0, "B", 690))}
    out = {"positive": all(fields.values()) and voy, "fields": fields, "voynich_B": voy,
           "negative": max(wrong.values()) < .5, "wrong_key_reader": wrong,
           "lever": len(set(lever.values())) == 2, "lever_lines_sha256": lever, "text": x}
    S.dump("control.json", out)
    print(json.dumps({k: v for k, v in out.items() if k != "text"}, indent=1))
    sys.exit(0 if out["positive"] and out["negative"] and out["lever"] else 1)


def hashtext():
    """The two set-order texts written and scored under the caller's PYTHONHASHSEED."""
    res = {key(j): fresh(score_text, j)[1] for j in (CONTROL, CHANGED)}
    print(json.dumps({"texts": res, "voynich_B": S.voynich("B")}))


def hashseeds():
    res = {}
    for k in "01234":
        args = [*sys.argv[1:3], str(BASE / f"hash{k}"), *sys.argv[4:7], "hashtext"]
        r = subprocess.run([sys.executable, "-P", "-s", "-B", __file__, *args], env=os.environ | {"PYTHONHASHSEED": k},
                           capture_output=True, text=True, check=True)
        res[k] = json.loads(r.stdout.splitlines()[-1])
        print("PYTHONHASHSEED", k, "identical" if res[k] == res["0"] else "DIFFERS", flush=True)
    assert res["0"]["texts"][key(CONTROL)] == load(S.OUT / "control.json")["text"]
    same = {k: res[k] == res["0"] for k in "1234"}
    S.dump("hashseeds.json", {"identical_to_seed_0": same, "texts": res["0"]["texts"],
                              "differing": {k: res[k] for k, v in same.items() if not v}})


def bands():
    """Voynich B value and half-width of the band for the three tie-break measures."""
    v = S.E.VOY["B"]
    types, edge = v["t448"]["types"], v["t448"]["edge"]
    return {"types": (types, max(.25 * types, S.SC.FLOOR["types"])), "split": (v["split"], .25 * v["split"]),
            "edge": (edge, max(.25 * edge, S.SC.FLOOR["edge"]))}


def cell(n, q, xs):
    c = {"n": n, "q": q, "eligible": False}
    if any("undecodable" in x for x in xs): return c
    med = statistics.median
    c.update(reader=min(x["recovered"] for x in xs), shared=max(x["shared"] for x in xs),
             edges_changed=max(x["edges_changed"] for x in xs), misses=med(len(x["misses"]) for x in xs),
             missed=sorted(collections.Counter(t for x in xs for t in x["misses"]).items()),
             types=med(x["t448"]["types"] for x in xs), split=med(x["split_full"] for x in xs),
             edge=med(x["t448"]["edge"] for x in xs), edge_gates=med(x["gates"]["edge"] for x in xs),
             singletons=med(x["gates"]["single"] for x in xs), h2=med(x["gates"]["h2c"] for x in xs),
             R=med(x["t448"]["R"] for x in xs), wordmi=med(x["t448"]["wordmi"] for x in xs),
             near=med(x["t448"]["near"] for x in xs))
    b = bands()
    c["outside"] = sum(max(0, abs(c[k] - v) - w) / v for k, (v, w) in b.items())
    c["off"] = sum(abs(c[k] - v) / v for k, (v, w) in b.items())
    c["eligible"] = c["reader"] >= .99 and not c["shared"] and not c["edges_changed"]
    return c


def rank(c): return c["misses"], c["outside"], c["off"], -c["n"], c["q"]


def pick(cells, names): return min(names, key=lambda k: rank(cells[k])) if names else None


def name(n, q): return f"n{n}_q{round(q * 100):03d}"


def fit():
    assert load(S.OUT / "control.json")["positive"]
    jobs = [(n, q, "B", s) for n in N_GRID for q in Q_GRID for s in FIT]
    grid = pooled(jobs)
    cells = {name(n, q): cell(n, q, [grid[key((n, q, "B", s))] for s in FIT]) for n in N_GRID for q in Q_GRID}
    old = load(T1834 / "fit.json")["texts"]
    best = pick(cells, [k for k, c in cells.items() if c["eligible"]])
    unfiltered = pick(cells, [k for k, c in cells.items() if "misses" in c])
    S.dump("fit.json", {"voynich": {L: S.voynich(L) for L in "AB"}, "texts": grid, "cells": cells,
                        "t535_from_t1834": cell(*T535, [old[f"B_n6_f08_seed{s}"] for s in FIT]),
                        "chosen": best, "chosen_without_eligibility": unfiltered})
    print("chosen", best, "without eligibility", unfiltered)


def condition(res, chosen):
    """The plan's four checks on the chosen cell's held-out B medians."""
    mine = [res[key((*chosen, "B", s))] for s in SEEDS]
    base = [res[key((*T535, "B", s))] for s in SEEDS]
    if any("undecodable" in x for x in mine): return {"judged": False}
    c = cell(*chosen, mine)
    matched = lambda xs, t: sum(t not in x["misses"] for x in xs) >= 3
    lost = [t for t in S.T448.KEYS if matched(base, t) and not matched(mine, t)]
    checks = {k: abs(c[k] - v) <= w for k, (v, w) in bands().items()}
    checks["no_trait_lost"] = not lost
    return {"judged": True, "values": {k: c[k] for k in bands()}, "bands": bands(), "lost": lost, "checks": checks,
            "met": all(checks.values())}


def heldout():
    fit_ = load(S.OUT / "fit.json")
    c = fit_["cells"][fit_["chosen"]]
    chosen = (c["n"], c["q"])
    jobs = [(n, q, L, s) for n, q in (chosen, T535) for L in "BA" for s in SEEDS]
    res = pooled(jobs)
    old = load(T1834 / "heldout.json")
    same = {f"{L}_seed{s}": plain(res[key((*T535, L, s))]) == old["texts"][f"{L}_n6_f08_seed{s}"] for L in "BA" for s in SEEDS}
    voy = {L: S.voynich(L) for L in "AB"}
    assert plain(voy) == old["voynich"]
    S.dump("heldout.json", {"chosen": list(chosen), "t535": list(T535), "voynich": voy, "texts": res,
                            "t535_reproduced": same, "condition": condition(res, chosen)})
    assert all(same.values()), "T535 cell differs from T1834"
    (S.OUT / "texts").mkdir(exist_ok=True)
    for n, q, L, s in jobs:
        if (n, q) != chosen: continue
        for ext in ("lines.jsonl", "layout.json"):
            shutil.copyfile(BASE / f"q{round(q * 100):03d}/n{n}_f08/{L}_seed{s}.{ext}", S.OUT / f"texts/{L}_seed{s}.{ext}")


if __name__ == "__main__":
    stage = sys.argv[7]
    if stage != "hashtext": assert os.environ.get("PYTHONHASHSEED") == "0"
    assert not sys.flags.ignore_environment
    setup()
    {"control": control, "hashtext": hashtext, "hashseeds": hashseeds, "fit": fit, "heldout": heldout}[stage]()
