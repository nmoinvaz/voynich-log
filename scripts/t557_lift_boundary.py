"""T557: does a glyph-tied pen lift between table entries or inside them drive edge coupling? Plan: results/t557/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t557_lift_boundary.py REPO BIBLES WORK DL OUTDIR SLOTDL"""
import collections, json, multiprocessing, os, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t546_final_pen_lift as E  # noqa: E402

W, T, C, K, M, N, U, R, SC, SLOT, F, J, S22 = E.W, E.T, E.C, E.K, E.M, E.N, E.U, E.R, E.SC, E.SLOT, E.F, E.J, E.S22
ARMS = ("inside", "between")
CELLS = {"inside": [(pf, po) for pf in (.95, .5) for po in (.1, .3)],
         "between": [(pf, po) for pf in (.95, .85) for po in (.1, .3)]}
FIT, SEEDS, BAR = range(480, 483), range(750, 755), .99
BLIND = {"inside": .85, "between": .1}  # p_w of arm inside, p_h of arm between
LIFT = {"arm": "inside", "f": 1.0, "o": 1.0, "blind": 1.0}
placed = E.place
md = []


def chance(glyph, prefix):
    """Chance of a space after a written unit ending in this glyph."""
    if prefix == (LIFT["arm"] == "between"): return LIFT["blind"]
    return LIFT["f"] if glyph in E.FINAL else LIFT["o"]


def place(units, q, seed, f):
    if LIFT["arm"] == "between":
        E.PEN.update(arm="half", a=LIFT["f"], b=LIFT["o"])  # line width sums both lifts
    else:
        s = N.stream(units, "tab", q)
        ends = [x[k - 1] in E.FINAL for u, x in zip(units[:E.EST], s[:E.EST])
                if len(u) == 2 and (k := W.halves(u, x)) is not None]
        mean = LIFT["o"] + (LIFT["f"] - LIFT["o"]) * (sum(ends) / len(ends))
        E.PEN.update(arm="off", a=LIFT["blind"], b=mean)  # line width by T544's formula
    return placed(units, q, seed, f)


def generate(arm, L, pf, po, seed, blind=None):
    LIFT.update(arm=arm, f=pf, o=po, blind=BLIND[arm] if blind is None else blind)
    K.EDGE = True; M.DESKS.clear()
    return C.gen(L, T.CELL["h"], T.CELL["r"], 0, seed)


def stem(job):
    kind, arm, L, a, b, seed = job
    if kind == "grid": return OUT / "grid" / f"{arm}_f{round(a * 100):03d}_o{round(b * 100):03d}_{L}_seed{seed}"
    return OUT / f"{arm}_{L}_seed{seed}"


def write(job):
    kind, arm, L, a, b, seed = job
    try: X, truth = generate(arm, L, a, b, seed)
    except RuntimeError as e: return job, None, {"undecodable": str(e)}
    pen = {**W.COUNT, "tokens": sum(W.SIZES.values()),
           "four or more": sum(v for k, v in W.SIZES.items() if k >= 4) / sum(W.SIZES.values()), "ends": dict(E.ENDS)}
    ds, count = M.desks("revise", L, T.CELL["r"], seed)
    p = stem(job)
    Path(f"{p}.lines.jsonl").write_text(F.dump(X)); Path(f"{p}.layout.json").write_text(S22.layout(X))
    rec = E.recover(X, truth, L, ds)
    return job, X, {"recovered": rec, "lines needing skips": W.COUNT["lines needing skips"], "pen": pen, "shared": S22.shared(ds),
                    "edges_changed": sum(K.ends(s) != K.ends(M.BASE[c]) for d in ds for c, s in d.G.items()), **count}


def say(*lines):
    md.extend(lines); (OUT / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(lines), flush=True)


def key(job): return "|".join(map(str, job))


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    C.setup(); K.T8.edits = K.edits; F.place = place; E.chance = chance
    OUT = U.OUT; RES = HERE.parent / "results"
    (OUT / "grid").mkdir(parents=True, exist_ok=True)
    res = {"runs": {}, "arms": {}, "controls": {}}

    def dump(): (OUT / "t557.json").write_text(json.dumps(res, indent=1) + "\n")

    def stop(verdict):
        res["verdict"] = verdict; dump(); print("verdict:", verdict, flush=True); sys.exit()

    say("## T557 controls", "", "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.", "")
    words = SC.words(SC.structure("B"))
    total, last = collections.Counter(g for w in words for g in w), collections.Counter(w[-1] for w in words)
    E.FINAL.update(g for g in total if 2 * last[g] >= total[g])
    res["final"] = sorted(E.FINAL)
    c0 = E.FINAL == set("ynrlmgbu")
    say(f"0. Final set from {len(words):,} Voynich B words: {' '.join(res['final'])} ({'as T546' if c0 else 'DIFFERS FROM T546'}).")

    old44 = json.load(open(RES / "t544/t544.json"))["runs"]
    old46 = json.load(open(RES / "t546/t546.json"))["runs"]
    spec = (("1", "inside", (.1, .1, None), 660, "t544/{}_seed660", lambda L: old44[f"verdict|{L}|0.85|0.1|660"]),
            ("2", "between", (.85, .3, 0.0), 680, "t546/cell/{}_seed680", lambda L: old46[f"verdict|cell|{L}|0.85|0.3|680"]))
    ok = {arm: True for arm in ARMS}
    for n, arm, (pf, po, blind), seed, name, was in spec:
        for L in "BA":
            X, truth = generate(arm, L, pf, po, seed, blind)
            ref = RES / name.format(L)
            same = [F.dump(X) == Path(f"{ref}.lines.jsonl").read_text(), S22.layout(X) == Path(f"{ref}.layout.json").read_text()]
            got = E.recover(X, truth, L, M.desks("revise", L, T.CELL["r"], seed)[0])
            then = was(L)["recovered"]
            res["controls"][f"{arm}|{L}"] = {"identical": same, "recovered": got, "then": then}
            ok[arm] &= all(same) and got == then and got >= BAR
            say(f"{n}. Arm {arm}, p_f {pf}, p_o {po}, blind {BLIND[arm] if blind is None else blind}, against "
                f"`results/{name.format(L)}`: lines {'byte-identical' if same[0] else 'DIFFER'}, layout "
                f"{'byte-identical' if same[1] else 'DIFFERS'}; reader {got:.4%}, recorded {then:.4%}.")
    res["slot_controls"] = SLOT.controls()
    say("4. T518 classifier controls:", *(f"   - {x.strip()}" for x in SLOT.md[-3:]))
    ratio = {L: J.ratio_of(SC.words(SC.structure(L))) for L in "AB"}
    join = {L: W.regular_join(SC.structure(L)) for L in "AB"}
    c4 = (round(ratio["A"]["ratio"], 2), round(ratio["B"]["ratio"], 2)) == (.95, 1.09)
    c4b = (round(100 * join["A"], 1), round(100 * join["B"], 1)) == (8.2, 6.8)
    say(f"   T529 ratio on the Voynich: A {ratio['A']['ratio']:.2f}, B {ratio['B']['ratio']:.2f} ({'pass' if c4 else 'FAIL'})",
        f"   Adjacent pairs joining regular, Voynich: A {join['A']:.1%}, B {join['B']:.1%} ({'pass' if c4b else 'FAIL'})")
    if not (c0 and all(ok.values()) and res["slot_controls"] and c4 and c4b): stop("control-failed")

    for L in "AB":
        T.VOY[L] = {"words": SC.words(SC.structure(L))}
        slot = SLOT.score(T.VOY[L]["words"])
        m = R.measure(U.V[L])
        T.VOY[L].update(t448=m["t448"], near=m["near"], split=C.joins(SC.words(U.V[L]))[1], gates=C.D9.gate_measures(N.flat(U.V[L])),
                        tok_R=slot["tok_R"], typ_R=slot["typ_R"], t529=ratio[L], join=join[L])
    res["voynich"] = {L: {k: v for k, v in x.items() if k != "words"} for L, x in T.VOY.items()}
    pool = multiprocessing.get_context("fork").Pool(2)  # forked after VOY, FINAL and the patches are set
    run = lambda j: res["runs"][key(j)]

    def batch(jobs):
        texts = {}
        for j, X, x in pool.imap_unordered(write, jobs, 1):
            texts[j] = X; res["runs"][key(j)] = x; dump()
            print("wrote", j, x.get("undecodable") or (round(x["recovered"], 4), x["lines needing skips"]), flush=True)
        say("", "| Kind | Arm | Section | p_f | p_o | Seed | Recovered | Lines read with skips | Shared | Edges changed | Written words | Pairs split |",
            "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
            *(f"| {k} | {m} | {L} | {a} | {b} | {s} | " + ("undecodable |" if "undecodable" in (x := run((k, m, L, a, b, s))) else
              f"{x['recovered']:.2%} | {x['lines needing skips']} | {x['shared']} | {x['edges_changed']} | {x['pen']['tokens']:,} | "
              f"{x['pen'].get('pair split', 0):,} |") for k, m, L, a, b, s in jobs))
        if any("undecodable" in run(j) or run(j)["shared"] or run(j)["edges_changed"] for j in jobs): stop("control-failed")
        return texts

    def scored(texts):
        for j, x in pool.imap_unordered(E.score, list(texts.items()), 1):
            run(j).update(x); dump()
            print("scored", j, len(x["misses"]), x["misses"], round(x["split"], 3), round(x["gates"]["single"], 3),
                  round(x["gates"]["edge"], 3), flush=True)

    scored(batch([("grid", m, "B", a, b, s) for m in ARMS for a, b in CELLS[m] for s in FIT]))
    v = T.VOY["B"]["split"]
    for arm in ARMS:
        A = res["arms"][arm] = {}
        runs = lambda c: [run(("grid", arm, "B", *c, s)) for s in FIT]
        miss = {c: statistics.median(len(x["misses"]) for x in runs(c)) for c in CELLS[arm]}
        med = {c: statistics.median(x["split"] for x in runs(c)) for c in CELLS[arm]}
        passing = [c for c in CELLS[arm] if all(x["recovered"] >= BAR for x in runs(c))]
        eligible = [c for c in passing if abs(med[c] - v) <= .25 * v]
        A.update(fit_misses={f"{a}|{b}": x for (a, b), x in miss.items()}, fit_split={f"{a}|{b}": x for (a, b), x in med.items()},
                 passing=passing, eligible=eligible)
        if eligible: A["chosen"] = min(eligible, key=lambda c: (miss[c], abs(med[c] - v), -c[0], c[1]))
        elif passing: A["chosen"] = min(passing, key=lambda c: abs(med[c] - v))
        say("", f"Arm {arm}: cells with all three readings at 99% or more: {passing}; with split share within 25%: {eligible}; "
            f"chosen: {A.get('chosen')}{'' if eligible else ' (no eligible cell)'}.")
        dump()
    if any("chosen" not in res["arms"][m] for m in ARMS): stop("control-failed")

    ver = [("verdict", m, L, *res["arms"][m]["chosen"], s) for m in ARMS for L in "BA" for s in SEEDS]
    texts = batch(ver)
    low = {j[1] for j in ver if run(j)["recovered"] < BAR}
    say("", f"Arms with a verdict text read under 99%: {sorted(low) or 'none'}")
    scored({j: X for j, X in texts.items() if j[1] not in low})

    for arm in ARMS:
        A = res["arms"][arm]
        if arm in low: continue
        checks = {}
        for L in "BA":
            V, xs = T.VOY[L], [run(("verdict", arm, L, *A["chosen"], s)) for s in SEEDS]
            split = statistics.median(x["split"] for x in xs)
            edge, rr = (sum(k not in x["misses"] for x in xs) for k in ("edge", "R"))
            checks[L] = {"split": split, "edge": edge, "R": rr, "split_ok": abs(split - V["split"]) <= .25 * V["split"],
                         "edge_ok": edge >= 4, "R_ok": rr >= 4}
        A["checks"] = checks
        A["passes"] = bool(A["eligible"]) and all(c[k] for c in checks.values() for k in ("split_ok", "edge_ok", "R_ok"))
        say(f"Arm {arm}: {'passes' if A['passes'] else 'does not pass'} {checks}")
    if low: stop("control-failed")
    stop("favored" if res["arms"]["inside"]["passes"] != res["arms"]["between"]["passes"] else "refuted")
