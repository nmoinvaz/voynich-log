"""T564: T535's scribe with one habit changed at a time, for h2. Plan: results/t564/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t564_h2_sources.py REPO BIBLES WORK DL OUTDIR SLOTDL"""
import json, multiprocessing, os, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t535_combined_edge as T  # noqa: E402

C, K, M, N, U, R, SC, S22, SLOT, D9 = T.C, T.K, T.M, T.N, T.U, T.R, T.SC, T.S22, T.SLOT, T.C.D9
F = C.F
SEEDS = range(790, 795)
ARMS = ("base", "h0", "f0", "s0", "s3", "q1", "r0")
JOBS = [(arm, L, s) for s in SEEDS for L in "BA" for arm in ARMS]
Q, DECK, NEAR_ONE = dict(F.Q), {"A": 2, "B": 2}, 1 - 1e-9


def path(job):
    arm, L, seed = job
    return OUT / f"{arm}_{L}_seed{seed}"


def generate(job):
    arm, L, seed = job
    M.DECK = {"A": int(arm[1]), "B": int(arm[1])} if arm[0] == "s" else dict(DECK)
    F.Q.update({"A": 1.0, "B": 1.0} if arm == "q1" else Q)
    return T.generate((arm if arm in ("h0", "f0", "r0") else "full", L, seed))


def write(job):
    try: (Tx, truth), cell = generate(job)
    except RuntimeError as e: return job, {"undecodable": str(e)}
    ds, count = M.desks("revise", job[1], cell["r"], job[2])
    if job[0] == "q1": F.Q.update({"A": NEAR_ONE, "B": NEAR_ONE})
    p = path(job)
    Path(f"{p}.lines.jsonl").write_text(F.dump(Tx)); Path(f"{p}.layout.json").write_text(S22.layout(Tx))
    x = {"recovered": M.recover(Tx, truth, job[1], ds), "shared": S22.shared(ds), "habit": C.H.COUNT["habit"],
         "s": M.DECK[job[1]], "q": Q[job[1]] if job[0] != "q1" else 1.0, **cell}
    F.Q.update(Q)
    return job, x


def load(p):
    """A saved text back in pages and paragraphs."""
    words = iter([tuple(w) for w in json.loads(l)] for l in Path(f"{p}.lines.jsonl").read_text().splitlines())
    layout = json.loads(Path(f"{p}.layout.json").read_text())
    Tx = [[[next(words) if n else [] for n in para] for para in page] for page in layout]
    assert next(words, None) is None and F.dump(Tx) == Path(f"{p}.lines.jsonl").read_text() and S22.layout(Tx) == Path(f"{p}.layout.json").read_text()
    return Tx


def score(job):
    Tx = load(path(job))
    x = T.measure(Tx, job[1])
    x["misses"] = T.T448.misses(x["t448"], T.VOY[job[1]]["t448"])
    return job, x


def key(j): return "|".join(map(str, j))


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    C.setup(); K.T8.edits = K.edits
    OUT = U.OUT; OUT.mkdir(parents=True, exist_ok=True)
    res, md = {"runs": {}}, []

    def dump(): (OUT / "t564.json").write_text(json.dumps(res, indent=1) + "\n")

    def say(*lines):
        md.extend(lines); (OUT / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(lines), flush=True)

    say("## T564 controls", "", "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.", "")
    old = HERE.parent / "results" / "t535" / "B_seed610"
    Tx = T.generate(("full", "B", 610))[0][0]
    same = [F.dump(Tx) == Path(f"{old}.lines.jsonl").read_text(), S22.layout(Tx) == Path(f"{old}.layout.json").read_text()]
    res["reproduced"] = same
    say(f"1. T535 B seed 610: lines {'byte-identical' if same[0] else 'DIFFER'}, layout {'byte-identical' if same[1] else 'DIFFERS'}.")
    if not all(same): res["verdict"] = "control-failed"; dump(); sys.exit("control-failed")

    pool = multiprocessing.get_context("fork").Pool(2)
    for j, x in pool.imap_unordered(write, JOBS, 1):
        res["runs"][key(j)] = x; dump(); print("wrote", j, x, flush=True)
    pool.close(); pool.join()
    run = lambda j: res["runs"][key(j)]
    say("", "2. Reader, bar 99%:", "", "| Arm | Section | Seed | s | h | f | r | q | Recovered | Shared | Habit draws | Flag |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|",
        *(f"| {a} | {L} | {s} | " + ("undecodable | | | | | | | |" if "undecodable" in (x := run((a, L, s))) else
          f"{x['s']} | {x['h']} | {x['f']} | {x['r']} | {x['q']} | {x['recovered']:.2%} | {x['shared']} | {x['habit']} | "
          f"{'UNDER 99%' if x['recovered'] < .99 else ''} |") for a in ARMS for L in "BA" for s in SEEDS))

    for L in "AB":
        T.VOY[L] = {"words": SC.words(SC.structure(L))}
        slot = SLOT.score(T.VOY[L]["words"])
        m = R.measure(U.V[L])
        T.VOY[L].update(t448=m["t448"], near=m["near"], split=C.joins(SC.words(U.V[L]))[1], gates=D9.gate_measures(N.flat(U.V[L])),
                        tok_R=slot["tok_R"], typ_R=slot["typ_R"])
    res["voynich"] = {L: {k: v for k, v in x.items() if k != "words"} for L, x in T.VOY.items()}
    pool = multiprocessing.get_context("fork").Pool(2)  # fork here so the workers hold VOY
    for j, x in pool.imap_unordered(score, [j for j in JOBS if "undecodable" not in run(j)], 1):
        run(j).update(x); dump()
        print("scored", j, round(x["gates"]["h2c"], 3), len(x["misses"]), x["misses"], flush=True)
    print("done", flush=True)
