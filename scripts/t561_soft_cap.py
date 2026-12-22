"""T561: T546's scribe usually, not always, lifts once a written word holds two half-units. Plan: results/t561/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t561_soft_cap.py REPO BIBLES WORK DL OUTDIR SLOTDL"""
import collections, inspect, json, math, multiprocessing, os, random, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t546_final_pen_lift as G  # noqa: E402
import t547_unit_cap as H7  # noqa: E402

W, T, C, K, M, N, U, R, SC, S22, SLOT, F, P, J = G.W, G.T, G.C, G.K, G.M, G.N, G.U, G.R, G.SC, G.S22, G.SLOT, G.F, G.P, G.J
CAP, CELL = 2, (.95, .1)
CS, FIT, SEEDS, BAR = (.95, .85, .7), range(480, 483), range(760, 765), .99
C_ = {"c": 0.0}
HALF = collections.Counter()  # written words by half-units, a whole word counting 2
md = []


def parts_of(u, x):
    """(half-units, chance of a space) of each part of a spelled unit."""
    k = W.halves(u, x) if len(u) == 2 and G.PEN["arm"] != "cell" else None
    if k is None: return [(2, G.chance(x[-1], False))]
    return [(1, G.chance(x[k - 1], True)), (1, G.chance(x[-1], False))]


def expected(units, s, c):
    """Written words expected from the glyph chances and the cap, and the units counted."""
    n = len(units) if G.PEN["arm"] == "off" else min(G.EST, len(units))
    state, total = {0: 1.0}, 0.0
    for u, x in zip(units[:n], s[:n]):
        for size, p in parts_of(u, x):
            after = collections.defaultdict(float)
            for h, q in state.items():
                over = 0 < h < CAP and h + size > CAP
                for new, w in ((True, 1.0),) if not h else ((True, c), (False, 1 - c)) if over else ((False, 1.0),):
                    if new: total += q * w
                    h2 = min(size if new else h + size, CAP)
                    space = p if h2 < CAP else 1.0 if c >= 1 else p + (1 - p) * c
                    after[0] += q * w * space
                    after[h2] += q * w * (1 - space)
            state = after
    return total, n


def place(units, q, seed, f):
    """G.place with a full word closed by chance c when the glyph habit would run on."""
    c = C_["c"]
    s = N.stream(units, "tab", q)
    if c:
        spaces, n_units = expected(units, s, c)
        per_word = n_units / spaces
    elif G.PEN["arm"] == "off":
        uni = sum(len(u) == 1 for u in units)
        per_word = len(units) / (uni * G.PEN["a"] + (len(units) - uni) * (G.PEN["b"] + G.PEN["a"]))
    else:
        spaces = 0.0
        for u, x in zip(units[:G.EST], s[:G.EST]):
            spaces += G.chance(x[-1], False)
            k = W.halves(u, x) if len(u) == 2 and G.PEN["arm"] == "half" else None
            if k is not None: spaces += G.chance(x[k - 1], True)
        per_word = min(G.EST, len(units)) / spaces
    scale = SC.mean_len(s[:20000]) / F.VM_[0] * per_word
    sc, pen = N.Scribe("tab", q, seed), random.Random(f"pen {seed}")
    sc.coin = random.Random(f"near {seed}")
    lift = random.Random(f"cap {seed}")
    Out, truth, i, last = [], [], 0, None
    W.COUNT.clear(); W.SIZES.clear(); G.ENDS.clear(); HALF.clear()
    for sk in F.SK_[0]:
        pg = []
        sc.hist = collections.deque(maxlen=P.W)
        for n, w in sk:
            lines, cur, size, half, cl, count, down = [], [], [], [], 0, 0, False
            while True:
                if down and i < len(units) and len(units[i]) == 1 and half[-1] < CAP < half[-1] + 2 and lift.random() < c:
                    down = False; W.COUNT["forced before a whole word"] += 1
                if count >= n and not down: break
                if i == len(units): raise RuntimeError("plaintext used up")
                u = units[i]; i += 1
                if not cur: last = None
                x = N.glyphs(sc.word(u, last))
                if not down and cur and cl + len(x) > w * scale:
                    lines.append(cur); W.SIZES.update(size); HALF.update(half); cur, size, half, cl = [], [], [], 0
                    x = N.glyphs(sc.word(u, None))
                k = W.halves(u, x) if len(u) == 2 else None
                parts = [(x, u, False, 2)] if k is None else [(x[:k], u, True, 1), (x[k:], "", False, 1)]
                for n_part, (part, letters, prefix, weight) in enumerate(parts):
                    # a pair that does not split; whole words are dealt with above
                    if down and len(u) == 2 and half[-1] < CAP < half[-1] + weight and lift.random() < c:
                        down = False; W.COUNT["forced before an unsplit pair"] += 1
                    if down:
                        cur[-1] += part; truth[-1] += letters; size[-1] += 1; half[-1] += weight; W.COUNT["no space"] += 1
                    else:
                        cur.append(part); truth.append(letters); size.append(1); half.append(weight); count += 1
                        W.COUNT["pair split"] += bool(n_part)
                    where = "prefix" if prefix else "end"
                    G.ENDS[where] += 1; G.ENDS[where + " final"] += part[-1] in G.FINAL
                    down = not pen.random() < G.chance(part[-1], prefix)
                    if down and half[-1] >= CAP and lift.random() < c: down = False; W.COUNT["forced"] += 1
                sc.hist.append(x)
                cl += len(x); last = x[-1]
            lines.append(cur); W.SIZES.update(size); HALF.update(half); pg.append(lines)
        Out.append(pg)
    return Out, truth


def reference():
    """T547's own place as a hard cap of 2, with only its pen chance and width expectation replaced."""
    src = inspect.getsource(H7.place)
    for old, new in (
            ('spaces = words_expected(units, CAP["k"], pw, ph) if CAP["k"] else uni * pw + (len(units) - uni) * (ph + pw)',
             "spaces, n_units = expected(units, s, 1.0)"),
            ("(len(units) / spaces)", "(n_units / spaces)"),
            ("down = not pen.random() < p\n", "down = not pen.random() < G.chance(part[-1], m is not None and n_part == 0)\n")):
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    space = {**H7.__dict__, "expected": expected, "G": G}
    exec(compile(src, "t547 place, glyph chance", "exec"), space)
    return space["place"]


def generate(L, c, seed, arm="half", a=CELL[0], b=CELL[1]):
    C_["c"] = c; F.place = place
    return G.generate(arm, L, a, b, seed)


def stem(job):
    kind, L, c, seed = job
    return OUT / f"{L}_seed{seed}" if kind == "verdict" else OUT / "grid" / f"c{round(c * 100):03d}_{L}_seed{seed}"


def pen_counts():
    n = sum(HALF.values())
    return {**W.COUNT, "tokens": n, "half units": {str(a): b for a, b in sorted(HALF.items())}, "ends": dict(G.ENDS)}


def recovery(X, truth, L, seed):
    ds = M.desks("revise", L, T.CELL["r"], seed)[0]
    return G.recover(X, truth, L, ds)


def write(job):
    kind, L, c, seed = job
    try: X, truth = generate(L, c, seed)
    except RuntimeError as e: return job, None, {"undecodable": str(e)}
    pen = pen_counts()
    ds, count = M.desks("revise", L, T.CELL["r"], seed)
    p = stem(job)
    Path(f"{p}.lines.jsonl").write_text(F.dump(X)); Path(f"{p}.layout.json").write_text(S22.layout(X))
    rec = G.recover(X, truth, L, ds)
    return job, X, {"recovered": rec, "lines needing skips": W.COUNT["lines needing skips"], "pen": pen, "shared": S22.shared(ds),
                    "edges_changed": sum(K.ends(s) != K.ends(M.BASE[c_]) for d in ds for c_, s in d.G.items()), **count}


def score(item):
    job, X = item
    x = W.measure(X, job[1])
    x["misses"] = T.T448.misses(x["t448"], T.VOY[job[1]]["t448"])
    return job, x


def say(*lines):
    md.extend(lines); (OUT / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(lines), flush=True)


def key(job): return "|".join(map(str, job))


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    C.setup(); K.T8.edits = K.edits
    OUT = U.OUT; RES = HERE.parent / "results"
    (OUT / "grid").mkdir(parents=True, exist_ok=True)
    res = {"runs": {}}

    def dump(): (OUT / "t561.json").write_text(json.dumps(res, indent=1) + "\n")

    def stop(verdict):
        res["verdict"] = verdict; dump(); print("verdict:", verdict, flush=True); sys.exit()

    def against(name, X):
        return [F.dump(X) == (RES / f"{name}.lines.jsonl").read_text(), S22.layout(X) == (RES / f"{name}.layout.json").read_text()]

    said = lambda s: f"lines {'byte-identical' if s[0] else 'DIFFER'}, layout {'byte-identical' if s[1] else 'DIFFERS'}"
    say("## T561 controls", "", "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.", "")
    words = SC.words(SC.structure("B"))
    total, final = collections.Counter(g for w in words for g in w), collections.Counter(w[-1] for w in words)
    G.FINAL.update(g for g in total if 2 * final[g] >= total[g])
    c0 = G.FINAL == set("ynrlmgbu")
    say(f"0. Final set from {len(words):,} Voynich B words: {' '.join(sorted(G.FINAL))} ({'as planned' if c0 else 'DIFFERS'}).")

    X, truth = generate("B", 0.0, 680)
    same = against("t546/B_seed680", X)
    got = recovery(X, truth, "B", 680)
    was = json.load(open(RES / "t546/t546.json"))["runs"]["verdict|half|B|0.95|0.1|680"]["recovered"]
    res["control_c0"] = {"identical": same, "recovered": got, "t546": was}
    c1 = all(same) and got == was
    say(f"1. c 0 against T546 B seed 680: {said(same)}; reader {got:.4%}, T546's {was:.4%}.")

    hard = reference()
    H7.CAP["k"] = CAP
    res["control_c1"] = {}
    c2 = True
    for seed in (630, 680):
        X, truth = generate("B", 1.0, seed)
        mine, over = (F.dump(X), S22.layout(X)), sum(v for n, v in HALF.items() if n > CAP)
        F.place = hard
        Y = G.generate("half", "B", *CELL, seed)[0]
        eq = [F.dump(Y) == mine[0], S22.layout(Y) == mine[1]]
        res["control_c1"][str(seed)] = {"identical": eq, "over cap": over}
        c2 &= all(eq) and not over
        say(f"2. c 1 against T547's own place on the T546 base, B seed {seed}: {said(eq)}; words over two half-units: {over}.")

    X, truth = generate("B", 1.0, 690, "off", .85, .1)
    same = against("t547/B_seed690", X)
    res["control_t547"] = same
    c3 = all(same)
    say(f"3. c 1, glyph rule off (.85, .1), against T547 B seed 690: {said(same)}.")
    G.PEN.update(arm="off", a=.85, b=.1)
    units = [("a",), ("a", "b")] * 500
    stream = [("o", "y")] * 1000
    keep, W.halves = W.halves, lambda u, x: 1
    pair = expected(units, stream, 1.0)[0], H7.words_expected(units, CAP, .85, .1)
    W.halves = keep
    res["control_expected"] = pair
    c4 = math.isclose(*pair, rel_tol=1e-12)
    say(f"4. Expected written words at c 1, this script {pair[0]:.6f}, T547's words_expected {pair[1]:.6f}.")

    res["slot_controls"] = SLOT.controls()
    say("5. T518 classifier controls:", *(f"   - {x.strip()}" for x in SLOT.md[-3:]))
    ratio = {L: J.ratio_of(SC.words(SC.structure(L))) for L in "AB"}
    join = {L: W.regular_join(SC.structure(L)) for L in "AB"}
    c5 = (round(ratio["A"]["ratio"], 2), round(ratio["B"]["ratio"], 2)) == (.95, 1.09)
    c5b = (round(100 * join["A"], 1), round(100 * join["B"], 1)) == (8.2, 6.8)
    say(f"   T529 ratio on the Voynich: A {ratio['A']['ratio']:.2f}, B {ratio['B']['ratio']:.2f} ({'pass' if c5 else 'FAIL'})",
        f"   Adjacent pairs joining regular, Voynich: A {join['A']:.1%}, B {join['B']:.1%} ({'pass' if c5b else 'FAIL'})")

    res["control_reader"] = {}
    for c in CS:
        X, truth = generate("B", c, 630)
        got = recovery(X, truth, "B", 630)
        res["control_reader"][str(c)] = got
        say(f"6. Reader on B seed 630 at c {c}: {got:.2%} ({'pass' if got >= BAR else 'FAIL'}).")
    c6 = all(x >= BAR for x in res["control_reader"].values())
    F.place = place
    if not (c0 and c1 and c2 and c3 and c4 and res["slot_controls"] and c5 and c5b and c6): stop("control-failed")

    for L in "AB":
        T.VOY[L] = {"words": SC.words(SC.structure(L))}
        slot = SLOT.score(T.VOY[L]["words"])
        m = R.measure(U.V[L])
        T.VOY[L].update(t448=m["t448"], near=m["near"], split=C.joins(SC.words(U.V[L]))[1], gates=C.D9.gate_measures(N.flat(U.V[L])),
                        tok_R=slot["tok_R"], typ_R=slot["typ_R"], t529=ratio[L], join=join[L])
    res["voynich"] = {L: {k: v for k, v in x.items() if k != "words"} for L, x in T.VOY.items()}
    pool = multiprocessing.get_context("fork").Pool(2)  # forked after VOY and G.FINAL are set
    run = lambda j: res["runs"][key(j)]

    def batch(jobs):
        texts = {}
        for j, X, x in pool.imap_unordered(write, jobs, 1):
            texts[j] = X; res["runs"][key(j)] = x; dump()
            print("wrote", j, x.get("undecodable") or (round(x["recovered"], 4), x["lines needing skips"]), flush=True)
        say("", "| Kind | Section | c | Seed | Recovered | Lines read with skips | Shared | Edges changed | Written words | Forced after a part | Forced before a whole word | Pairs split |",
            "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
            *(f"| {k} | {L} | {c} | {s} | " + ("undecodable |" if "undecodable" in (x := run((k, L, c, s))) else
              f"{x['recovered']:.2%} | {x['lines needing skips']} | {x['shared']} | {x['edges_changed']} | {x['pen']['tokens']:,} | "
              f"{x['pen'].get('forced', 0):,} | {x['pen'].get('forced before a whole word', 0):,} | {x['pen'].get('pair split', 0):,} |")
              for k, L, c, s in jobs))
        if any("undecodable" in run(j) or run(j)["shared"] or run(j)["edges_changed"] for j in jobs): stop("control-failed")
        return texts

    def scored(texts):
        for j, x in pool.imap_unordered(score, list(texts.items()), 1):
            run(j).update(x); dump()
            print("scored", j, len(x["misses"]), x["misses"], round(x["split"], 3), round(x["gates"]["single"], 3),
                  round(x["t448"]["types"]), round(x["t448"]["CV"], 3), flush=True)

    fit = [("grid", "B", c, s) for c in CS for s in FIT]
    scored(batch(fit))
    V = T.VOY["B"]
    fitmed = lambda c, g: statistics.median(g(run(("grid", "B", c, s))) for s in FIT)
    res["fit"] = {str(c): {"split": fitmed(c, lambda x: x["split"]), "single": fitmed(c, lambda x: x["gates"]["single"]),
                           "CV": fitmed(c, lambda x: x["t448"]["CV"]), "misses": fitmed(c, lambda x: len(x["misses"]))} for c in CS}
    off_split = lambda c: abs(res["fit"][str(c)]["split"] - V["split"]) / V["split"]
    off_single = lambda c: abs(res["fit"][str(c)]["single"] - V["gates"]["single"]) / V["gates"]["single"]
    readable = [c for c in CS if all(run(("grid", "B", c, s))["recovered"] >= BAR for s in FIT)]
    if not readable: stop("control-failed")
    eligible = [c for c in readable if off_split(c) <= .25 and off_single(c) <= .10]
    if eligible:
        best = min(eligible, key=lambda c: (res["fit"][str(c)]["misses"], off_single(c), -c))
    else:
        best = min(readable, key=lambda c: (max(off_split(c) / .25, off_single(c) / .10), res["fit"][str(c)]["misses"], -c))
    res.update(readable=readable, eligible=eligible, chosen=best); dump()
    say("", f"Cells with all three readings at 99% or more: {readable}. Eligible (split share within 25%, singletons within "
        f"10%): {eligible}. Run on the fresh seeds: c {best}.")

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
        types, cv = five(L, lambda x: x["t448"]["types"]), five(L, lambda x: x["t448"]["CV"])
        split, single = five(L, lambda x: x["split"]), five(L, lambda x: x["gates"]["single"])
        miss = five(L, lambda x: len(x["misses"]))
        checks[L] = {"types": types, "cv": cv, "split": split, "single": single, "misses": miss,
                     "types_ok": abs(types - V["t448"]["types"]) <= .10 * V["t448"]["types"],
                     "cv_ok": SC.match("CV", cv, V["t448"]["CV"]),
                     "split_ok": abs(split - V["split"]) <= .25 * V["split"],
                     "single_ok": abs(single - V["gates"]["single"]) <= .10 * V["gates"]["single"],
                     "misses_ok": miss <= {"B": 2, "A": 3}[L]}
    res["checks"] = checks
    favored = best in eligible and all(c[x] for c in checks.values() for x in ("types_ok", "cv_ok", "split_ok", "single_ok", "misses_ok"))
    on_fit = [c for c in CS if off_single(c) <= .10 and SC.match("CV", res["fit"][str(c)]["CV"], T.VOY["B"]["t448"]["CV"])]
    on_fresh = all(x["single_ok"] and x["cv_ok"] for x in checks.values())
    res["both_on_fit"], res["both_on_fresh"] = on_fit, on_fresh
    stop("favored" if favored else "refuted" if not on_fit and not on_fresh else "undecided")
