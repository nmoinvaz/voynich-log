"""T718 calibration of the half plant on the pooled text. Plan: results/t718/plan.md.
Usage: t718_calib.py REPO BIBLES SCRIPTS DL OUTDIR PHASE READING ITEM LANG
PHASE: search | check.  ITEM: 1 | 3.  LANG: A | B.
search: bisection (4 steps) plus linear interpolation for q on paired pooled bases and plants.
check:  one check round on fresh paired draws; moves q by a secant step when it fails (the plan allows 3 checks).
State in OUTDIR/calib_READING_ITEM_LANG.json."""
import json, statistics, sys, time
from pathlib import Path
ARGS = sys.argv[:]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t718_common as C  # noqa: E402
sys.argv = ARGS
P = C.P

LOGGED = {"ZL3b": {"1": {"A": .8482965169933885, "B": .5412274389477061}, "3": {"A": 6.0441855742728405, "B": 11.786554719428628}},
          "IT2a": {"1": {"A": .65, "B": .43}, "3": {"A": 5.76, "B": 11.12}}}
NSEARCH = {"1": 30, "3": 8}
NCHECK = {"1": 100, "3": 24}
TOL, MAXCHECK = .10, 3


def evaluators(B, lang, item):
    S, PP = C.pooled(B, lang); ids = B["ids"][lang]
    if item == "1":
        tab = C.core_table(S)
        return (lambda seed: C.value1(C.base_S(S, ids, seed))["gain"],
                lambda seed, q, pseed: C.value1(C.plant_S(C.base_S(S, ids, seed), tab, q, pseed))["gain"])
    tab = C.first_table(PP)
    return (lambda seed: C.value3(C.base_P(PP, seed))["f"],
            lambda seed, q, pseed: C.value3(C.plant_P(C.base_P(PP, seed), tab, q, pseed))["f"])


def run_search(base, plant, logged, item, st):
    n = NSEARCH[item]; seeds = [718100 + i for i in range(n)]
    b = [base(s) for s in seeds]; bm = statistics.mean(b); target = (bm + logged) / 2
    print("search base mean", round(bm, 4), "target", round(target, 4), flush=True)
    memo = {0.0: bm}

    def f(q):
        if q not in memo:
            memo[q] = statistics.mean(plant(s, q, 718300 + i) for i, s in enumerate(seeds)); print("  q", q, "mean", round(memo[q], 4), flush=True)
        return memo[q]
    lo, hi = 0.0, 1.0
    for _ in range(4):
        mid = (lo + hi) / 2
        if f(mid) < target: lo = mid
        else: hi = mid
    flo, fhi = f(lo), f(hi)
    q = lo + (target - flo) / (fhi - flo) * (hi - lo) if fhi > flo else (lo + hi) / 2
    q = min(1.0, max(.005, q))
    st["search"] = dict(draws=n, base_mean=bm, target=target, curve={str(k): v for k, v in sorted(memo.items())}, bracket=[lo, hi],
                        slope=(fhi - flo) / (hi - lo) if hi > lo else None)
    st["q"] = q
    print("search q", q, flush=True)


def run_check(base, plant, logged, item, st):
    r = len(st["checks"]) + 1; n = NCHECK[item]; q = st["q"]
    seeds = [718200 + 1000 * r + i for i in range(n)]
    b = [base(s) for s in seeds]; p = [plant(s, q, 719200 + 1000 * r + i) for i, s in enumerate(seeds)]
    bm, pm = statistics.mean(b), statistics.mean(p); target = (bm + logged) / 2
    ok = abs(pm - target) <= TOL * abs(target)
    st["checks"].append(dict(round=r, q=q, draws=n, base=b, plant=p, base_mean=bm, plant_mean=pm, target=target, ok=ok, ratio=pm / target))
    print("check", r, "q", round(q, 4), "base", round(bm, 3), "plant", round(pm, 3), "target", round(target, 3), "ok" if ok else "NOT ok", flush=True)
    if ok:
        st["ok"] = True
        return
    if r >= MAXCHECK:
        st["ok"] = False; st["stopped"] = "3 checks failed"; return
    pts = [(c["q"], c["plant_mean"] - c["target"]) for c in st["checks"]]
    if len(pts) >= 2 and pts[-1][0] != pts[-2][0] and pts[-1][1] != pts[-2][1]:
        (q1, d1), (q2, d2) = pts[-2], pts[-1]; nq = q2 - d2 * (q2 - q1) / (d2 - d1)
    else:
        nq = q - pts[-1][1] / st["search"]["slope"]
    st["q"] = min(1.0, max(.005, nq))


if __name__ == "__main__":
    repo, out = ARGS[1], Path(ARGS[5]); phase, reading, item, lang = ARGS[6:10]
    P.setup(ARGS[1], ARGS[2], ARGS[4]); out.mkdir(parents=True, exist_ok=True)
    f = out / f"calib_{reading}_{item}_{lang}.json"
    st = json.loads(f.read_text()) if f.exists() else dict(reading=reading, item=item, lang=lang, logged=LOGGED[reading][item][lang], checks=[], ok=None)
    t0 = time.time()
    B = C.load(repo, reading); base, plant = evaluators(B, lang, item)
    if phase == "search":
        if "search" in st: raise SystemExit("search already done")
        run_search(base, plant, st["logged"], item, st)
    else:
        if st["ok"] is not None: raise SystemExit(f"calibration already settled: ok={st['ok']}")
        run_check(base, plant, st["logged"], item, st)
    f.write_text(json.dumps(st, indent=1))
    print(reading, item, lang, phase, f"{time.time() - t0:.0f}s", flush=True)
