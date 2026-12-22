"""T553: T535's scribe drawing each revised glyph by its pair count on the tables. Plan: results/t553/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t553_h2_revisions.py REPO BIBLES WORK DL OUTDIR SLOTDL"""
import collections, json, multiprocessing, os, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gates  # noqa: E402
import t535_combined_edge as T  # noqa: E402

C, K, M, N, U, R, SC, S22, SLOT, D9 = T.C, T.K, T.M, T.N, T.U, T.R, T.SC, T.S22, T.SLOT, T.C.D9
SEEDS, FLOOR, BAR = range(730, 735), .5, 2.146
ARMS = ("full", "replace")  # only full decides
JOBS = [(arm, L, s) for arm in ARMS for L in "BA" for s in SEEDS]
RES = HERE.parent / "results"
MODE, PART, REVISE, md = {"draw": "full"}, {}, M.revise, []


def edits(part, ok):
    PART["old"] = part
    return K.edits(part, ok)


class Hand:
    """The scribe's random draws, weighted by how often the new left-hand pair stands on the sheet he copies."""
    def __init__(self, rnd, tab):
        self.rnd = rnd
        self.pairs = collections.Counter(p for s in tab.values() for g in [M.glyphs(s)] for p in zip(g, g[1:]))

    def weight(self, s):
        if MODE["draw"] == "uniform": return 1
        old, new = PART["old"], M.glyphs(s)
        i = next((i for i, (a, b) in enumerate(zip(old, new)) if a != b), min(len(old), len(new) - 1))
        return max(self.pairs[new[i - 1], new[i]], FLOOR)

    def sample(self, *a): return self.rnd.sample(*a)

    def choices(self, cands, held):
        p = [self.weight(s) for s in cands]
        if MODE["draw"] == "replace": return self.rnd.choices(cands, p)
        if len(set(p)) == 1: return self.rnd.choices(cands, held)
        return self.rnd.choices(cands, [a * b for a, b in zip(held, p)])

    def choice(self, cands):
        p = [self.weight(s) for s in cands]
        return self.rnd.choice(cands) if len(set(p)) == 1 else self.rnd.choices(cands, p)[0]


def revise(old, r, rnd, count): return REVISE(old, r, Hand(rnd, old), count)


def generate(job):
    arm, L, seed = job
    MODE["draw"] = "full" if arm == "r0" else arm
    return T.generate(("r0" if arm == "r0" else "full", L, seed))


def path(job):
    arm, L, seed = job
    return (OUT if arm == "full" else OUT / arm) / f"{L}_seed{seed}"


def save(Tx, job):
    p = path(job)
    Path(f"{p}.lines.jsonl").write_text(C.F.dump(Tx)); Path(f"{p}.layout.json").write_text(S22.layout(Tx))


def write(job):
    try: (Tx, truth), cell = generate(job)
    except RuntimeError as e: return job, {"undecodable": str(e)}
    ds, count = M.desks("revise", job[1], cell["r"], job[2])
    save(Tx, job)
    return job, {"recovered": M.recover(Tx, truth, job[1], ds), "shared": S22.shared(ds),
                 "edges_changed": sum(K.ends(s) != K.ends(M.BASE[c]) for d in ds for c, s in d.G.items()),
                 "per_quire": [sum(s != a.G[c] for c, s in b.G.items()) for a, b in zip(ds, ds[1:])], **count}


def null(job):
    (Tx, _), _ = generate(job)
    save(Tx, job)
    return job, SC.drift(SC.equal_pages(Tx))


def score(job):
    (Tx, _), _ = generate(job)
    assert C.F.dump(Tx) == Path(f"{path(job)}.lines.jsonl").read_text()
    x = T.measure(Tx, job[1])
    V = T.VOY[job[1]]["t448"]
    x["misses"] = T.T448.misses(x["t448"], V)
    x["drift_match"] = bool(SC.match("drift", x["t448"]["drift"], V["drift"]))
    return job, x


def saved_h2(stem):
    g = D9.gate_measures([[w for w in json.loads(l)] for l in Path(f"{stem}.lines.jsonl").read_text().splitlines()])
    return {"h2c": g["h2c"], "h2g": g["h2g"]}


def say(*lines):
    md.extend(lines); (OUT / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(lines), flush=True)


def key(j): return "|".join(map(str, j))


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    C.setup(); M.T8.edits = edits; M.revise = revise
    OUT = U.OUT
    for a in ("replace", "r0"): (OUT / a).mkdir(parents=True, exist_ok=True)
    res = {"cell": T.CELL, "floor": FLOOR, "runs": {}}

    def dump(): (OUT / "t553.json").write_text(json.dumps(res, indent=1) + "\n")

    def stop(verdict):
        res["verdict"] = verdict; dump(); print("verdict:", verdict, flush=True); sys.exit()

    say("## T553 controls", "", "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.", "")
    old = RES / "t535" / "B_seed610"
    Tx = generate(("uniform", "B", 610))[0][0]
    same = [C.F.dump(Tx) == Path(f"{old}.lines.jsonl").read_text(), S22.layout(Tx) == Path(f"{old}.layout.json").read_text()]
    moved = C.F.dump(generate(("full", "B", 610))[0][0]) != Path(f"{old}.lines.jsonl").read_text()
    res["reproduced"], res["rule_changes_text"] = same, moved
    say(f"1. Every pair weight 1 against T535 B seed 610: lines {'byte-identical' if same[0] else 'DIFFER'}, "
        f"layout {'byte-identical' if same[1] else 'DIFFERS'}. With pair counts the text {'differs' if moved else 'IS UNCHANGED'}.")
    res["slot_controls"] = SLOT.controls()
    say("3. T518 classifier controls:", *(f"   - {x.strip()}" for x in SLOT.md[-3:]))
    if not (all(same) and moved and res["slot_controls"]): stop("control-failed")

    pool = multiprocessing.get_context("fork").Pool(2)
    r0 = dict(pool.map(null, [("r0", L, s) for L in "BA" for s in SEEDS], 1))
    res["r0_drift"] = {key(j): d for j, d in r0.items()}
    ok = not any(rho >= .1 and p < .01 for rho, p in r0.values())
    say("", "2. r 0:", "", "| Section | Seed | Drift rho | p |", "|---|---:|---:|---:|",
        *(f"| {L} | {s} | {r0['r0', L, s][0]:+.3f} | {r0['r0', L, s][1]:.3f} |" for L in "BA" for s in SEEDS), "", f"No drift: {ok}")
    if not ok: stop("control-failed")

    for j, x in pool.imap_unordered(write, JOBS, 1):
        res["runs"][key(j)] = x; dump(); print("wrote", j, x, flush=True)
    run = lambda j: res["runs"][key(j)]
    say("", "4. Tables and reader:", "",
        "| Arm | Section | Seed | Recovered | Shared | Entries with an edge changed | Draws | Stuck | Entries changed per quire |",
        "|---|---|---:|---:|---:|---:|---:|---:|---|",
        *(f"| {a} | {L} | {s} | " + ("undecodable | - | - | - | - | - |" if "undecodable" in (x := run((a, L, s))) else
          f"{x['recovered']:.2%} | {x['shared']} | {x['edges_changed']} | {x['tried']} | {x['stuck']} | {' '.join(map(str, x['per_quire']))} |")
          for a, L, s in JOBS))
    bad = [j for j in JOBS if j[0] == "full" and ("undecodable" in run(j) or run(j)["recovered"] < .99 or run(j)["shared"] or run(j)["edges_changed"])]
    say("", f"Controls pass on the verdict texts: {not bad}")
    if bad: stop("control-failed")

    for L in "AB":
        T.VOY[L] = {"words": SC.words(SC.structure(L))}
        slot = SLOT.score(T.VOY[L]["words"])
        m = R.measure(U.V[L])
        T.VOY[L].update(t448=m["t448"], near=m["near"], split=C.joins(SC.words(U.V[L]))[1], gates=D9.gate_measures(N.flat(U.V[L])),
                        tok_R=slot["tok_R"], typ_R=slot["typ_R"])
    res["voynich"] = {L: {k: v for k, v in x.items() if k != "words"} for L, x in T.VOY.items()}
    res["t535_h2"] = {f"{L}|{s}": saved_h2(RES / "t535" / f"{L}_seed{s}") for L in "BA" for s in T.SEEDS}
    pool.close(); pool.join()
    pool = multiprocessing.get_context("fork").Pool(2)  # fork again so the workers hold VOY
    for j, x in pool.imap_unordered(score, [j for j in JOBS if "undecodable" not in run(j)], 1):
        run(j).update(x); dump()
        print("scored", j, len(x["misses"]), x["misses"], round(x["gates"]["h2c"], 3), x["t448"]["drift"], flush=True)

    old = json.loads((RES / "t535" / "t535.json").read_text())["runs"]
    five = lambda L: [run(("full", L, s)) for s in SEEDS]
    med = lambda L, f: statistics.median(map(f, five(L)))
    res["summary"] = s = {L: {"h2c": med(L, lambda x: x["gates"]["h2c"]), "drift_matched": sum(x["drift_match"] for x in five(L)),
                              "split": med(L, lambda x: x["split"]), "misses": med(L, lambda x: len(x["misses"])),
                              "t535_split": statistics.median(old[f"full|{L}|{i}"]["split"] for i in T.SEEDS),
                              "t535_h2c": statistics.median(res["t535_h2"][f"{L}|{i}"]["h2c"] for i in T.SEEDS)} for L in "BA"}
    favored = s["B"]["h2c"] <= BAR and all(x["drift_matched"] == 5 and x["split"] >= x["t535_split"] and x["misses"] <= 2 for x in s.values())
    print(s, flush=True)
    stop("favored" if favored else "refuted" if s["B"]["h2c"] > BAR or min(x["drift_matched"] for x in s.values()) < 3 else "undecided")
