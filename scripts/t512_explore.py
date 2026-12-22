"""T512 exploratory, chosen after the fit: two other decodability rules on B. Usage as t512_revised_tables.py."""
import json, multiprocessing, os, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t512_revised_tables as M  # noqa: E402

R_GRID = (.01, .05, .2, .7)
ARMS = {"strict": (True, True), "no_check": (False, False)}


STEM = M.stem


def prefix(arm):
    """Keep each rule's texts under its own name."""
    M.stem = lambda *a: f"{arm}_{STEM(*a)}"


def write_text(job):
    r, seed = job
    try: M.save(M.text("revise", "B", r, seed)[0], M.stem("revise", "B", r, seed))
    except RuntimeError as e: return f"{M.stem('revise', 'B', r, seed)}: {e}"


def stuck(job):
    """Letter pairs with no spelling the scribe accepts, on the worst quire's tables."""
    r, seed = job; worst = 0
    for d in M.desks("revise", "B", r, seed)[0]:
        pre, suf = ([s for c, s in d.G.items() if M.column(c) == role] for role in ("prefix", "suffix"))
        ok = {(c[-1], e[-1]) for c, p in d.G.items() if M.column(c) == "prefix" for e, q in d.G.items() if M.column(e) == "suffix"
              if p + q not in d.unigrams and (p + q not in d.catalog or d.catalog[p + q] == {(c, e)})}
        letters = {c[-1] for c in d.G}
        worst = max(worst, len(letters) ** 2 - len(ok))
    return worst


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    M.R.setup(); M.OUT = M.U.OUT / "explore"; M.OUT.mkdir(parents=True, exist_ok=True)
    M.N.glyphs = M.glyphs; M.BASE.update(M.N.G)
    for role in M.ROLES:
        M.GRAMMAR[role] = set().union(*(M.T8.pairs(M.glyphs(s)) for c, s in M.BASE.items() if M.column(c) == role))
    for L in "AB": M.QUIRES[L] = M.quires(L); M.TV[L] = M.R.measure(M.U.V[L])
    if os.environ.get("T512_STAGE") == "verdict":
        # strict tables at the r the registered choice rule picks among them, fresh seeds and held-out A
        M.STRICT, out = True, {}
        prefix("strict")
        with multiprocessing.get_context("fork").Pool(2) as pool:
            for j, x in pool.imap_unordered(M.run, [(L, .05, i) for L in "BA" for i in M.SEEDS], 1):
                out["|".join(map(str, j))] = {k: v for k, v in x.items() if k != "t448"} | ({"traits": x["t448"]} if "t448" in x else {})
                (M.OUT / "strict_verdict.json").write_text(json.dumps(out, indent=1) + "\n")
                print(j, x.get("undecodable") or (round(x["recovered"], 4), round(x["t448"]["drift"][0], 3), round(x["near"], 3), x["misses"]), flush=True)
        sys.exit()
    if os.environ.get("T512_STAGE") == "texts":
        for arm, (M.STRICT, M.CHECK) in ARMS.items():
            prefix(arm); M.DESKS.clear()
            with multiprocessing.get_context("fork").Pool(2) as pool:
                print([e for e in pool.map(write_text, [(r, i) for r in R_GRID for i in M.FIT_SEEDS], 1) if e], flush=True)
        sys.exit()
    jobs = [("B", r, i) for r in R_GRID for i in M.FIT_SEEDS]
    res = {"stuck_pairs_registered": {}}
    with multiprocessing.get_context("fork").Pool(2) as pool:
        for (r, i), n in zip([j[1:] for j in jobs], pool.map(stuck, [j[1:] for j in jobs], 1)):
            res["stuck_pairs_registered"][f"{r}|{i}"] = n
    print("stuck", res["stuck_pairs_registered"], flush=True)
    for arm, (M.STRICT, M.CHECK) in ARMS.items():
        prefix(arm); M.DESKS.clear(); res[arm] = {}
        with multiprocessing.get_context("fork").Pool(2) as pool:
            for j, x in pool.imap_unordered(M.run, jobs, 1):
                res[arm]["|".join(map(str, j))] = {k: v for k, v in x.items() if k != "t448"} | ({"traits": x["t448"]} if "t448" in x else {})
                (M.OUT / "explore.json").write_text(json.dumps(res, indent=1) + "\n")
                print(arm, j, x.get("undecodable") or (round(x["recovered"], 4), round(x["t448"]["drift"][0], 3), round(x["near"], 3), x["misses"]), flush=True)
