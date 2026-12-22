"""T743. Rerun T739's binomial gate on every listed seven-pair unit. Plan: results/t743/plan.md.

Usage: t743_gate.py REPO BIBLES SCRIPTS DL OUTDIR fixture|hand2|regate|task NAME [--mutate=NAME]
Planted and exchanged data only; no observed count is computed.
"""
import json
import sys
from bisect import bisect_left
from math import exp, lgamma, log
from pathlib import Path
from random import Random

ARGS = sys.argv[:]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.argv = ARGS[:5]
import t739_gate as T9  # noqa: E402
sys.argv = ARGS

B, G = T9.B, T9.G
MUTATE = next((a.split("=")[1] for a in ARGS if a.startswith("--mutate=")), "")
SEED, TRIALS, DRAWS, RATIO = 743, 200, 10000, 1.37
RESULTS = HERE.parent / "results"
UNITS = json.loads((RESULTS / "t743/units.json").read_text())
ALPHA = .05


def load_module(name):
    argv, sys.argv = sys.argv, ARGS[:5]
    try:
        return __import__(name)
    finally:
        sys.argv = argv


def tail_binomial(n, p, cut):
    """P(Binomial(n, p) >= cut)."""
    if cut <= 0 or p >= 1:
        return 1.0 if cut <= n else 0.0
    return sum(exp(lgamma(n + 1) - lgamma(k + 1) - lgamma(n - k + 1) + k * log(p) + (n - k) * log(1 - p)) for k in range(cut, n + 1))


def predicted(n, e, cut, null_share):
    """Detection if every plant completes: the drawn goal or the copy's own total reaches the cut."""
    if cut is None:
        return 0.0
    g = tail_binomial(n, min(1.0, RATIO * e / n), cut)
    return g + (1 - g) * null_share


def adapter(n, e, level, null, draw, total, plant, seed):
    """T739's binomial trials for a unit with its own null and plant. plant(state, goal, rng) -> (state, completed)."""
    rng = Random(seed)
    values = sorted(null(rng))
    over = lambda x: len(values) - bisect_left(values, x)
    cut = next((x for x in range(n + 2) if (1 + over(x)) / (1 + len(values)) < level), None)
    pb = min(1.0, RATIO * e / n)
    detected = completed = planted = 0
    for _ in range(TRIALS):
        state, ok = draw(rng), True
        goal = T9.binomial(n, pb, rng)
        if goal > total(state) or MUTATE == "down":
            state, ok = plant(state, goal, rng)
        t = total(state)
        planted += t
        completed += bool(ok)
        detected += bool(ok and cut is not None and t >= cut)
    share = 0.0 if cut is None else over(cut) / len(values)
    return dict(pairs=n, E=e, cut=cut, detected=detected, completed=completed, mean_planted=planted / TRIALS,
                predicted=predicted(n, e, cut, share))


def swept(rows, label, seed):
    x = T9.sweep_unit(rows, label, seed)
    return dict(pairs=x["pairs"], E=x["E"], cut=x["cut"], detected=x["detect"]["binomial"], completed=x["completed"]["binomial"],
                mean_planted=x["mean_planted"]["binomial"], fixed200=x["detect"]["fixed"],
                predicted=predicted(x["pairs"], x["E"], x["cut"], x["size"]["binomial"]))


def check(unit, got):
    tol = 1e-4 if unit["task"] == "t707" else 1e-9
    if abs(got["E"] - unit["E"]) > tol or (unit["pairs"] is not None and got["pairs"] != unit["pairs"]):
        raise ValueError(f"{unit['id']}: rebuilt n {got['pairs']}, E {got['E']} differ from logged {unit['pairs']}, {unit['E']}")


def rows_t705(dl, repo, u):
    return B.breaks(B.paragraphs(dl / "ivtff" / f"{u['reading']}-n.txt"))


def rows_t721(dl, repo, u):
    post, last, _, _ = T9.T.reading_rows(dl, u["reading"])
    return dict([("post-stem", post), ("last word before stem", last)])[u["unit"]]


def rows_t724(dl, repo, u):
    P = load_module("t724_partners")
    key = {"(i)": "post", "(ii)": "open", "(iii)": "own"}[u["unit"].split()[0]]
    return P.rows(P.load(dl, u["reading"]), key)


def rows_t726(dl, repo, u):
    L = load_module("t726_labels")
    if u["unit"] == "label pairs":
        return L.rows_for(dl, u["reading"])
    return L.to_rows(L.label_above(L.read_loci(dl, u["reading"])))


def rows_t730(dl, repo, u):
    N = load_module("t730_nosplit")
    _, us = N.load(dl, u["reading"])
    return N.rows(us, {"(i)": "above", "(ii)": "open"}[u["unit"].split()[0]])


def rows_t737(dl, repo, u):
    R = load_module("t737_rings")
    return R.ring_rows(R.read_loci(dl, u["reading"]))


def run_t662(dl, repo, u, seed):
    M = load_module("t662_turn")
    rows = M.classes(M.pairs_of(M.load(u["reading"], repo, dl)))[u["unit"]]
    upper, lower, pools = [r[1] for r in rows], [r[2] for r in rows], M.pools_of(rows)
    total = lambda s: M.hits(upper, s)

    def plant(s, goal, rng):
        if goal < total(s):
            return s, True
        return M.plant(upper, s, pools, goal - total(s), rng)

    return adapter(len(rows), M.exact_mean(upper, lower, pools), u["level"], lambda rng: [total(M.draw(lower, pools, rng)) for _ in range(DRAWS)],
                   lambda rng: M.draw(lower, pools, rng), total, plant, seed)


def shuffled_unit(M, paras, u, seed):
    """T668's null and plant on one list of paragraphs."""
    def plant(s, goal, rng):
        text, ok = M.plant(s, goal, rng)
        M.check_plant(s, text)
        return text, ok

    return adapter(sum(len(p) - 1 for p in paras), float(sum(M.expected(paras))), u["level"], lambda rng: M.null_of(paras, rng),
                   lambda rng: M.shuffled(paras, rng), M.total, plant, seed)


def run_t668(dl, repo, u, seed):
    M = load_module("t668_hands")
    name, _, variant = u["reading"].partition("_")
    by = M.groups(M.paragraphs(dl / "ivtff" / f"{name}-n.txt", variant))
    return shuffled_unit(M, by[u["unit"]], u, seed)


def run_t701(dl, repo, u, seed):
    S = load_module("t701_sections")
    by = {S.label(k): v for k, v in S.prep(dl, u["reading"]).items()}
    return shuffled_unit(S.T, by[u["unit"]], u, seed)


def run_t712(dl, repo, u, seed):
    Q = load_module("t712_quires")
    by = {Q.label(k): v for k, v in Q.prep(dl, u["reading"])[0].items()}
    return shuffled_unit(Q.T, by[u["unit"]], u, seed)


def run_t707(dl, repo, u, seed):
    M = load_module("t707_position")
    data = next(d for name, d in M.readings(repo, dl) if name == u["reading"])
    records = M.edges(data)[u["unit"]]
    groups = M.blind(records)

    def plant(s, goal, rng):
        if goal < M.total(s):
            return s, True
        before = [sorted(g[-1]) for g in s]
        ok = M.plant(s, rng, goal)
        if [sorted(g[-1]) for g in s] != before:
            raise ValueError("plant changed an inventory")
        return s, ok

    return adapter(len(records), float(sum(M.expected(groups).values())), u["level"], lambda rng: M.null(groups, rng)["AB"],
                   lambda rng: M.exchange(groups, rng), M.total, plant, seed)


def run_t708(dl, repo, u, seed):
    M = load_module("t708_glance")
    by = M.prepare(dl, u["reading"])["by"]

    def plant(s, goal, rng):
        text, ok = M.plant(s, goal, rng)
        M.B.check_plant(s, text)
        return text, ok

    return adapter(sum(len(a) for a, _ in by.values()), sum(M.B.expected(by)), u["level"], lambda rng: M.B.null_of(by, rng),
                   lambda rng: M.B.exchanged(by, rng), M.B.total, plant, seed)


ROWS = dict(t705=rows_t705, t721=rows_t721, t724=rows_t724, t726=rows_t726, t730=rows_t730, t737=rows_t737)
OWN = dict(t662=run_t662, t668=run_t668, t701=run_t701, t707=run_t707, t708=run_t708, t712=run_t712)


def run_task(dl, repo, out, task):
    res = {}
    for k, u in enumerate(UNITS):
        if u["task"] != task:
            continue
        if task in ROWS:
            if u["level"] != ALPHA:
                raise ValueError(f"{u['id']}: sweep_unit tests at {ALPHA}")
            got = swept(ROWS[task](dl, repo, u), u["id"], SEED + k)
        else:
            got = OWN[task](dl, repo, u, SEED + k)
        check(u, got)
        res[u["id"]] = got
        print(u["id"], {x: got[x] for x in ("E", "cut", "detected", "completed", "predicted")}, flush=True)
        (out / f"run_{task}.json").write_text(json.dumps(res, indent=1))


def run_regate(dl, out, only=""):
    """T739's own re-gate of the T732 and T736 units, compared with its committed file."""
    logged = {x["label"]: x for x in json.loads((RESULTS / "t739/regate.json").read_text())}
    whole = T9.sweep_unit
    if only:
        T9.sweep_unit = lambda rows, label, seed: whole(rows, label, seed) if label.endswith(only) else dict(label=label, E=0, detect={}, skipped=True)
    out.mkdir(parents=True, exist_ok=True)
    T9.run_regate(dl, out)
    got = [x for x in json.loads((out / "regate.json").read_text()) if not x.get("skipped")]
    differ = [x["label"] for x in got if x != logged[x["label"]]]
    for x in got:
        print(x["label"], "binomial", x["detect"]["binomial"], "logged", logged[x["label"]]["detect"]["binomial"])
    if differ or len(got) != (2 if only else len(logged)):
        raise SystemExit(f"regate differs from T739: {differ}, {len(got)} units")
    print(f"{len(got)} units identical to results/t739/regate.json")


def fixture():
    T9.fixture()
    for name, args in (("t662_turn", ()), ("t668_hands", ()), ("t707_position", ("",)), ("t708_glance", ())):
        load_module(name).fixture(*args)
    brute = sum(1 for m in range(2 ** 6) if bin(m).count("1") >= 4) / 2 ** 6
    if abs(tail_binomial(6, .5, 4) - brute) > 1e-12 or tail_binomial(6, .5, 0) != 1 or tail_binomial(6, .5, 7) != 0:
        raise ValueError("binomial tail differs from enumeration")
    seen = []
    flat = adapter(20, 2.0, .05, lambda rng: [5] * 99, lambda rng: 9, lambda s: s, lambda s, g, rng: (seen.append(g) or g, True), 1)
    if flat["cut"] != 6 or flat["mean_planted"] < 9 or flat["detected"] != TRIALS or any(g <= 9 for g in seen):
        raise ValueError("adapter fixture differs: plants must only go up")
    none = adapter(20, 2.0, .05, lambda rng: [5] * 99, lambda rng: 0, lambda s: s, lambda s, g, rng: (s, False), 1)
    if none["detected"] or none["completed"] > 30:
        raise ValueError("adapter fixture differs: a failed plant must not detect")


if __name__ == "__main__":
    repo, dl, out = Path(ARGS[1]).resolve(), Path(ARGS[4]).resolve(), Path(ARGS[5]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    phase = ARGS[6]
    if phase == "fixture":
        fixture()
        print("fixture ok")
    elif phase == "hand2":
        run_regate(dl, out / "hand2", "hand|2")
    elif phase == "regate":
        run_regate(dl, out / "regate")
    elif phase == "task":
        run_task(dl, repo, out, ARGS[7])
    else:
        raise ValueError(phase)
