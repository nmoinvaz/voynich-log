"""T541: T535's scribe runs two words together only where the joined word is slot-regular. Plan: results/t541/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t541_regular_joins.py REPO BIBLES WORK DL OUTDIR SLOTDL"""
import collections, json, multiprocessing, os, random, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t535_combined_edge as T  # noqa: E402
import t529_irregular_splits as I  # noqa: E402
import t463_slots as S  # noqa: E402

C, K, M, N, U, R, SC, S22, SLOT = T.C, T.K, T.M, T.N, T.U, T.R, T.SC, T.S22, T.SLOT
F, H, P = M.F, C.H, C.P
F_GRID, FIT, SEEDS, BAR = (.08, .15, .25), range(480, 483), range(640, 645), .99
RULE = {"regular": True}
JOINS = collections.Counter()
md = []


def regular(word):
    s = S.eva_to_slot("".join(word))
    return bool(s) and S.classify_word(s)[0] == "R"


def place(units, q, seed, f):
    """t521.place, joining only where the joined word passes the test."""
    s = N.stream(units, "tab", q); scale = SC.mean_len(s[:20000]) / F.VM_[0] / (1 - f)
    sc, join = N.Scribe("tab", q, seed), random.Random(f"fuse {seed}")
    sc.coin = random.Random(f"near {seed}")
    Out, truth, i, last = [], [], 0, None
    JOINS.clear()
    for sk in F.SK_[0]:
        pg = []
        sc.hist = collections.deque(maxlen=P.W)
        for n, w in sk:
            lines, cur, cl, count = [], [], 0, 0
            while True:
                fuse = bool(f and cur and join.random() < f)
                if count == n and not fuse: break
                if i == len(units): raise RuntimeError("plaintext used up")
                u = units[i]; i += 1
                if not cur: last = None
                x = N.glyphs(sc.word(u, last))
                if fuse:
                    ok = regular(cur[-1] + x)
                    JOINS["drawn"] += 1; JOINS["eligible"] += ok
                    if RULE["regular"] and not ok:
                        if count == n: i -= 1; break
                        fuse = False
                if fuse:
                    cur[-1] += x; truth[-1] += u; JOINS["made"] += 1
                else:
                    if cur and cl + len(x) > w * scale:
                        lines.append(cur); cur, cl = [], 0
                        x = N.glyphs(sc.word(u, None))
                    cur.append(x); truth.append(u); count += 1
                sc.hist.append(x)
                cl += len(x); last = x[-1]
            lines.append(cur); pg.append(lines)
        Out.append(pg)
    return Out, truth


def generate(L, f, seed, rule):
    RULE["regular"] = rule; K.EDGE = True; M.DESKS.clear()
    return C.gen(L, T.CELL["h"], T.CELL["r"], f, seed)


def stem(job):
    arm, L, f, seed = job
    return OUT / f"{L}_seed{seed}" if arm == "verdict" else OUT / "grid" / f"{arm}_f{round(f * 100):03d}_{L}_seed{seed}"


def write(job):
    arm, L, f, seed = job
    try: X, truth = generate(L, f, seed, arm != "free")
    except RuntimeError as e: return job, None, {"undecodable": str(e)}
    joins = dict(JOINS)
    ds, count = M.desks("revise", L, T.CELL["r"], seed)
    p = stem(job)
    Path(f"{p}.lines.jsonl").write_text(F.dump(X)); Path(f"{p}.layout.json").write_text(S22.layout(X))
    return job, X, {"recovered": M.recover(X, truth, L, ds), "shared": S22.shared(ds), "joins": joins,
                    "tokens": sum(map(len, N.flat(X))),
                    "edges_changed": sum(K.ends(s) != K.ends(M.BASE[c]) for d in ds for c, s in d.G.items()), **count}


def ratio_of(words):
    m = I.measure(words)
    return {"ratio": I.ratio(m), "split_R": I.share(m["R"]), "split_I": I.share(m["I"]), "n_R": m["R"][0], "n_I": m["I"][0]}


def score(item):
    job, X = item
    L = job[1]
    x = T.measure(X, L)
    x["misses"] = T.T448.misses(x["t448"], T.VOY[L]["t448"])
    x["t529"] = ratio_of(SC.words(X)[:len(T.VOY[L]["words"])])
    return job, x


def say(*lines):
    md.extend(lines); (OUT / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(lines), flush=True)


def key(job): return "|".join(map(str, job))


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    C.setup(); K.T8.edits = K.edits; F.place = place
    OUT = U.OUT; (OUT / "grid").mkdir(parents=True, exist_ok=True); RES = HERE.parent / "results"
    res = {"runs": {}}

    def dump(): (OUT / "t541.json").write_text(json.dumps(res, indent=1) + "\n")

    def stop(verdict):
        res["verdict"] = verdict; dump(); print("verdict:", verdict, flush=True); sys.exit()

    say("## T541 controls", "", "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.", "")
    X = generate("B", T.CELL["f"], 610, False)[0]
    same = [F.dump(X) == (RES / "t535/B_seed610.lines.jsonl").read_text(), S22.layout(X) == (RES / "t535/B_seed610.layout.json").read_text()]
    res["reproduced"] = same
    say(f"1. Join test off, f .08, against T535 B seed 610: lines {'byte-identical' if same[0] else 'DIFFER'}, "
        f"layout {'byte-identical' if same[1] else 'DIFFERS'}.")
    res["slot_controls"] = SLOT.controls()
    say("2. T518 classifier controls:", *(f"   - {x.strip()}" for x in SLOT.md[-3:]))
    voy_ratio = {L: ratio_of(SC.words(SC.structure(L))) for L in "AB"}
    c3 = (round(voy_ratio["A"]["ratio"], 2), round(voy_ratio["B"]["ratio"], 2)) == (.95, 1.09)
    say(f"3. T529 ratio on the Voynich: A {voy_ratio['A']['ratio']:.2f}, B {voy_ratio['B']['ratio']:.2f} ({'pass' if c3 else 'FAIL'})")
    if not (all(same) and res["slot_controls"] and c3): stop("control-failed")

    for L in "AB":
        T.VOY[L] = {"words": SC.words(SC.structure(L))}
        slot = SLOT.score(T.VOY[L]["words"])
        m = R.measure(U.V[L])
        T.VOY[L].update(t448=m["t448"], near=m["near"], split=C.joins(SC.words(U.V[L]))[1], gates=C.D9.gate_measures(N.flat(U.V[L])),
                        tok_R=slot["tok_R"], typ_R=slot["typ_R"], t529=voy_ratio[L])
    res["voynich"] = {L: {k: v for k, v in x.items() if k != "words"} for L, x in T.VOY.items()}
    pool = multiprocessing.get_context("fork").Pool(2)  # forked after VOY is set
    run = lambda j: res["runs"][key(j)]

    def batch(jobs):
        texts = {}
        for j, X, x in pool.imap_unordered(write, jobs, 1):
            texts[j] = X; res["runs"][key(j)] = x; dump(); print("wrote", j, x, flush=True)
        say("", "| Arm | Section | f | Seed | Recovered | Shared | Edges changed | Chances drawn | Eligible | Joined |",
            "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
            *(f"| {a} | {L} | {f:.2f} | {s} | " + ("undecodable | - | - | - | - | - |" if "undecodable" in (x := run((a, L, f, s))) else
              f"{x['recovered']:.2%} | {x['shared']} | {x['edges_changed']} | {x['joins']['drawn']} | "
              f"{x['joins']['eligible'] / x['joins']['drawn']:.1%} | {x['joins']['made']} |") for a, L, f, s in jobs))
        if any("undecodable" in run(j) or run(j)["shared"] or run(j)["edges_changed"] for j in jobs): stop("control-failed")
        return texts

    def scored(texts):
        for j, x in pool.imap_unordered(score, list(texts.items()), 1):
            run(j).update(x); dump()
            print("scored", j, len(x["misses"]), x["misses"], round(x["split"], 3), round(x["gates"]["single"], 3), flush=True)

    # fit on B; the free arm is for the graph only
    fit = [(a, "B", f, s) for a in ("regular", "free") for f in F_GRID for s in FIT]
    texts = batch(fit)
    passing = [f for f in F_GRID if all(run(("regular", "B", f, s))["recovered"] >= BAR for s in FIT)]
    say("", f"Grid rates with all three regular-join readings at 99% or more: {passing}")
    if not passing: stop("control-failed")
    scored(texts)
    v = T.VOY["B"]["split"]
    med = {f: statistics.median(run(("regular", "B", f, s))["split"] for s in FIT) for f in F_GRID}
    best = min(passing, key=lambda f: (abs(med[f] - v), f))
    res.update(fit_split=med, passing=passing, chosen=best); dump()
    print("chosen f", best, med, flush=True)

    ver = [("verdict", L, best, s) for L in "BA" for s in SEEDS]
    texts = batch(ver)
    low = [j for j in ver if run(j)["recovered"] < BAR]
    say("", f"Verdict texts all read at 99% or more: {not low}")
    if low: stop("control-failed")
    scored(texts)

    five = lambda L, g: statistics.median(g(run(("verdict", L, best, s))) for s in SEEDS)
    checks = {}
    for L in "BA":
        V = T.VOY[L]
        split, single = five(L, lambda x: x["split"]), five(L, lambda x: x["gates"]["single"])
        rs = [run(("verdict", L, best, s))["t529"]["ratio"] for s in SEEDS]
        ratio = None if None in rs else statistics.median(rs)
        miss = five(L, lambda x: len(x["misses"]))
        checks[L] = {"split": split, "single": single, "ratio": ratio, "misses": miss,
                     "split_ok": abs(split - V["split"]) <= .25 * V["split"],
                     "single_ok": abs(single - V["gates"]["single"]) <= .10 * V["gates"]["single"],
                     "ratio_ok": ratio is not None and .8 <= ratio <= 1.3, "misses_ok": miss <= {"B": 1, "A": 2}[L]}
    res["checks"] = checks
    favored = all(c[k] for c in checks.values() for k in ("split_ok", "single_ok", "ratio_ok", "misses_ok"))
    refuted = not any(abs(med[f] - v) <= .5 * v for f in passing)
    stop("favored" if favored else "refuted" if refuted else "undecided")
