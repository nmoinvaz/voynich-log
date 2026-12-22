"""T571: T535's scribe with only the chart's y entry changed, one arm per table. Plan: results/t571/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t571_y_to_q.py REPO BIBLES WORK DL OUTDIR SLOTDL"""
import json, multiprocessing, os, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t550_budget as V  # noqa: E402

E, C, K = V.E, V.C, V.K
M, N, U, F, S22, T448 = V.M, V.N, V.U, E.C.F, V.S22, V.T448
R2 = dict(U.CHARTS[F.CHART])
ARMS, SEEDS, CONTROL = list(N.TABLES), range(840, 845), ("gamma1", "B", 610)
JOBS = [(arm, L, s) for L in "BA" for arm in ARMS for s in SEEDS]
VOY, md = {}, []


def generate(job):
    arm, L, seed = job
    U.CHARTS[F.CHART] = {**R2, "y": arm}
    return E.generate(("full", L, seed))[0]


def key(job): arm, L, seed = job; return f"{arm}_{L}_seed{seed}"


def read(job, T, truth):
    return M.recover(T, truth, job[1], M.desks("revise", job[1], E.CELL["r"], job[2])[0])


def write(job):
    try: T, truth = generate(job)
    except RuntimeError as e: return job, {"undecodable": str(e)}
    (OUT / f"{key(job)}.lines.jsonl").write_text(F.dump(T)); (OUT / f"{key(job)}.layout.json").write_text(S22.layout(T))
    return job, {"recovered": read(job, T, truth)}


def score(job):
    T = generate(job)[0]
    assert F.dump(T) == (OUT / f"{key(job)}.lines.jsonl").read_text()
    x = V.measure(T, job[1])
    x["misses"] = T448.misses(x["t448"], VOY[job[1]]["t448"])
    return job, x


def q_shares():
    """Per table, its first-half and whole-word spellings and how many open with q."""
    out = {}
    for t in ARMS:
        x = [M.glyphs(s) for c, s in M.BASE.items() if c.split("_")[0] in ("unigram", "prefix") and c.split("_")[1] == t]
        out[t] = [sum(g[0] == "q" for g in x), len(x)]
    return out


def ranks(x):
    s = sorted(x)
    return [s.index(v) + (s.count(v) + 1) / 2 for v in x]


def rho(x, y): return statistics.correlation(ranks(x), ranks(y))


def say(*lines):
    md.extend(lines); (OUT / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(lines), flush=True)


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    V.setup()
    OUT = U.OUT; OUT.mkdir(parents=True, exist_ok=True); RES = HERE.parent / "results"
    shares = q_shares()
    res = {"r2": R2, "q_shares": shares, "cell": E.CELL, "runs": {}}
    assert R2["y"] == "gamma1" and [shares[t] for t in ARMS] == [[19, 46], [3, 46], [4, 46], [3, 46], [23, 46], [2, 46]]

    def save(): (OUT / "t571.json").write_text(json.dumps(res, indent=1) + "\n")

    def stop(verdict):
        res["verdict"] = verdict; save(); print("verdict:", verdict, flush=True); sys.exit()

    say("## T571 controls", "", "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.", "")
    T, truth = generate(CONTROL)
    same = [F.dump(T) == (RES / "t535/B_seed610.lines.jsonl").read_text(), S22.layout(T) == (RES / "t535/B_seed610.layout.json").read_text()]
    rec = read(CONTROL, T, truth)
    res["control"] = {"reproduced": same, "reader": rec}
    say(f"1. gamma1 arm (r2) against T535 B seed 610: lines {'byte-identical' if same[0] else 'DIFFER'}, "
        f"layout {'byte-identical' if same[1] else 'DIFFERS'}.", f"2. Reader on that text: {rec:.2%} ({'pass' if rec >= .99 else 'FAIL'}).")
    if not (all(same) and rec >= .99): stop("control-failed")

    pool = multiprocessing.get_context("fork").Pool(2)
    for j, x in pool.imap_unordered(write, JOBS, 1):
        res["runs"][key(j)] = x; save(); print("wrote", key(j), x, flush=True)
    pool.close(); pool.join()
    bad = sorted(k for k, x in res["runs"].items() if x.get("recovered", 0) < .99)
    low = min(x.get("recovered", 0) for x in res["runs"].values())
    say("", f"Reader on the {len(JOBS)} arm texts: lowest {low:.2%}; under 99% or undecodable: {', '.join(bad) or 'none'}.")
    if bad: stop("control-failed")

    for L in "AB": VOY[L] = V.voynich(L)
    res["voynich"] = VOY
    pool = multiprocessing.get_context("fork").Pool(2)  # forked now so the workers hold VOY
    for j, x in pool.imap_unordered(score, JOBS, 1):
        res["runs"][key(j)].update(x); save()
        print("scored", key(j), round(x["gates"]["edge"], 3), x["misses"], flush=True)
    pool.close(); pool.join()

    q = [a / b for a, b in (shares[t] for t in ARMS)]
    edge = {L: [statistics.median(res["runs"][key((t, L, s))]["gates"]["edge"] for s in SEEDS) for t in ARMS] for L in "BA"}
    res["edge"] = {L: dict(zip(ARMS, v)) for L, v in edge.items()}
    res["rho"] = {L: rho(q, v) for L, v in edge.items()}
    res["keep"] = res["edge"]["B"]["alpha"] / res["edge"]["B"]["gamma1"]
    r, keep = res["rho"]["B"], res["keep"]
    print("rho", res["rho"], "keep", keep, flush=True)
    stop("favored" if r >= .8 and keep >= .8 else "refuted" if keep < .6 or r <= .2 else "undecided")
