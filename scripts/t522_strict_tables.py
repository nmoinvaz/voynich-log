"""T522: T512's strict tables at r .05 on new seeds. Plan: results/t522/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t522_strict_tables.py REPO BIBLES WORK DL OUTDIR"""
import json, multiprocessing, os, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t512_explore as E  # noqa: E402

M = E.M
R_STRICT, SEEDS = .05, range(540, 545)
JOBS = [(L, r, s) for r in (R_STRICT, 0) for L in "BA" for s in SEEDS]


def name(L, r, seed): return f"{'' if r else 'r000_'}{L}_seed{seed}"


def layout(T): return json.dumps([[[len(ln) for ln in para] for para in page] for page in T], separators=(",", ":")) + "\n"


def shared(ds):
    """Spellings that two letters hold in one column, on any quire's tables."""
    out = 0
    for d in ds:
        for maps in (d.UNI, d.PRE, d.SUF): out += sum(len({a for _, a in v}) > 1 for v in maps.values())
    return out


def write(job):
    L, r, seed = job
    try: T, truth = M.text("revise", L, r, seed)
    except RuntimeError as e: return job, {"undecodable": str(e)}
    ds, count = M.desks("revise", L, r, seed)
    M.save(T, name(*job))
    return job, {"recovered": M.recover(T, truth, L, ds), "shared": shared(ds), "quires": len(ds), **count}


def score(job):
    L, r, seed = job
    T = M.text("revise", L, r, seed)[0]
    assert M.F.dump(T) == (M.OUT / f"{name(*job)}.lines.jsonl").read_text()
    m = M.R.measure(T)
    return job, {"t448": m["t448"], "split": m["split"], "gates": M.D9.gate_measures(M.N.flat(T))}


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    M.R.setup(); M.OUT = M.U.OUT; M.OUT.mkdir(parents=True, exist_ok=True); RES = M.OUT.parent
    M.N.glyphs = M.glyphs; M.BASE.update(M.N.G)
    for role in M.ROLES:
        M.GRAMMAR[role] = set().union(*(M.T8.pairs(M.glyphs(s)) for c, s in M.BASE.items() if M.column(c) == role))
    for L in "AB": M.QUIRES[L] = M.quires(L)
    M.STRICT = True
    md = ["## T522 controls", "", "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.",
          "", "### 1. T512's strict seed 500 reproduced", "", "| Layout | Lines | Layout file |", "|---|---|---|"]
    res = {}

    def say(*lines):
        md.extend(lines); (M.OUT / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(lines), flush=True)

    def stop(verdict):
        res["verdict"] = verdict; (M.OUT / "t522.json").write_text(json.dumps(res, indent=1) + "\n")
        print("verdict:", verdict); sys.exit()

    ok = True
    for L in "BA":
        T = M.text("revise", L, R_STRICT, 500)[0]
        old = RES / "t512" / "explore" / f"strict_{E.STEM('revise', L, R_STRICT, 500)}"
        same = [M.F.dump(T) == Path(f"{old}.lines.jsonl").read_text(), layout(T) == Path(f"{old}.layout.json").read_text()]
        ok &= all(same); res.setdefault("reproduced", {})[L] = same
        say(f"| {L} | " + " | ".join("byte-identical" if x else "DIFFERS" for x in same) + " |")
    if not ok: stop("control-failed")

    pool = multiprocessing.get_context("fork").Pool(2)
    runs = {}
    for j, x in pool.imap_unordered(write, JOBS, 1):
        runs[j] = x; print("wrote", j, x, file=sys.stderr, flush=True)
    say("", "### 2. Plaintext letters recovered (bar 99%), and spellings shared between letters on any table", "",
        "| Layout | r | Seed | Recovered | Shared | Table sets |", "|---|---:|---:|---:|---:|---:|",
        *(f"| {L} | {r:g} | {s} | " + ("undecodable | - | - |" if "undecodable" in runs[L, r, s] else
          f"{runs[L, r, s]['recovered']:.2%} | {runs[L, r, s]['shared']} | {runs[L, r, s]['quires']} |") for L, r, s in JOBS))
    res["runs"] = {"|".join(map(str, j)): runs[j] for j in JOBS}
    low = [j for j in JOBS if j[1] and ("undecodable" in runs[j] or runs[j]["recovered"] < .99)]
    say("", f"All r = {R_STRICT} texts at 99% or more: {not low}")
    if low: stop("control-failed")

    V = {L: {**M.R.measure(M.U.V[L]), "gates": M.D9.gate_measures(M.N.flat(M.U.V[L]))} for L in "AB"}
    res["voynich"] = {L: {"t448": v["t448"], "split": v["split"], "gates": v["gates"]} for L, v in V.items()}
    for j, x in pool.imap_unordered(score, [j for j in JOBS if "undecodable" not in runs[j]], 1):
        x["match"] = {k: M.SC.match(k, x["t448"][k], V[j[0]]["t448"][k]) for k in M.T448.KEYS}
        res["runs"]["|".join(map(str, j))].update(x)
        print("scored", j, round(x["t448"]["drift"][0], 3), x["t448"]["drift"][1], file=sys.stderr, flush=True)
    n = {L: sum(res["runs"][f"{L}|{R_STRICT}|{s}"]["match"]["drift"] for s in SEEDS) for L in "AB"}
    res["drift_matched"] = n
    stop("favored" if min(n.values()) == 5 else "refuted" if min(n.values()) < 3 else "undecided")
