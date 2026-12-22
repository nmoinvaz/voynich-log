"""T546: the cipher scribe lifts his pen after a unit that ends in a word-final glyph. Plan: results/t546/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t546_final_pen_lift.py REPO BIBLES WORK DL OUTDIR SLOTDL"""
import collections, json, math, multiprocessing, os, random, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t544_unit_spaces as W  # noqa: E402

T, C, K, M, N, U, R, SC, S22, SLOT, F, H, P, J = W.T, W.C, W.K, W.M, W.N, W.U, W.R, W.SC, W.S22, W.SLOT, W.F, W.H, W.P, W.J
FINAL = set()
CELLS = [(pf, po) for pf in (.95, .85) for po in (.1, .3)]
FIT, SEEDS, BAR, EST = range(480, 483), range(680, 685), .99, 20000
ARMS = ("half", "cell")
# arm "off" is T544's rule (a = p_w, b = p_h); "half" and "cell" use the final glyph (a = p_f, b = p_o)
PEN = {"arm": "off", "a": 1.0, "b": 0.0}
ENDS = collections.Counter()
md = []


def chance(glyph, prefix):
    """Chance of a space after a written unit ending in this glyph."""
    arm, a, b = PEN["arm"], PEN["a"], PEN["b"]
    if arm == "off": return b if prefix else a
    if prefix and arm == "cell": return 0.0
    return a if glyph in FINAL else b


def place(units, q, seed, f):
    """W.place with the chance of a space a function of the unit's last glyph."""
    s = N.stream(units, "tab", q)
    if PEN["arm"] == "off":
        uni = sum(len(u) == 1 for u in units)
        per_word = len(units) / (uni * PEN["a"] + (len(units) - uni) * (PEN["b"] + PEN["a"]))
    else:
        spaces = 0.0
        for u, x in zip(units[:EST], s[:EST]):
            spaces += chance(x[-1], False)
            k = W.halves(u, x) if len(u) == 2 and PEN["arm"] == "half" else None
            if k is not None: spaces += chance(x[k - 1], True)
        per_word = min(EST, len(units)) / spaces
    scale = SC.mean_len(s[:20000]) / F.VM_[0] * per_word
    sc, pen = N.Scribe("tab", q, seed), random.Random(f"pen {seed}")
    sc.coin = random.Random(f"near {seed}")
    Out, truth, i, last = [], [], 0, None
    W.COUNT.clear(); W.SIZES.clear(); ENDS.clear()
    for sk in F.SK_[0]:
        pg = []
        sc.hist = collections.deque(maxlen=P.W)
        for n, w in sk:
            lines, cur, size, cl, count, down = [], [], [], 0, 0, False
            while True:
                if count >= n and not down: break
                if i == len(units): raise RuntimeError("plaintext used up")
                u = units[i]; i += 1
                if not cur: last = None
                x = N.glyphs(sc.word(u, last))
                if not down and cur and cl + len(x) > w * scale:
                    lines.append(cur); W.SIZES.update(size); cur, size, cl = [], [], 0
                    x = N.glyphs(sc.word(u, None))
                k = W.halves(u, x) if len(u) == 2 else None
                parts = [(x, u, False)] if k is None else [(x[:k], u, True), (x[k:], "", False)]
                for n_part, (part, letters, prefix) in enumerate(parts):
                    if down:
                        cur[-1] += part; truth[-1] += letters; size[-1] += 1; W.COUNT["no space"] += 1
                    else:
                        cur.append(part); truth.append(letters); size.append(1); count += 1
                        W.COUNT["pair split"] += bool(n_part)
                    where = "prefix" if prefix else "end"
                    ENDS[where] += 1; ENDS[where + " final"] += part[-1] in FINAL
                    down = not pen.random() < chance(part[-1], prefix)
                sc.hist.append(x)
                cl += len(x); last = x[-1]
            lines.append(cur); W.SIZES.update(size); pg.append(lines)
        Out.append(pg)
    return Out, truth


def decode(glyphs, spaces, q, skip):
    size = len(glyphs)
    at = [{} for _ in range(size + 1)]
    at[0] = {"   ": (0.0, "")}
    log = W.log
    for i in range(size):
        if not at[i]: continue
        k = N.cls(glyphs[i - 1]) if i else None
        if skip:
            for ctx, (v, got) in at[i].items():
                if ctx not in at[i + 1] or v + W.SKIP > at[i + 1][ctx][0]: at[i + 1][ctx] = v + W.SKIP, got
        inside = []
        for j in range(i + 1, min(size, i + F.LONGEST) + 1):
            if j - 1 > i and j - 1 in spaces: inside.append(j - 1)
            if len(inside) > 1: break
            if j == size: end = 0.0
            else:
                c = chance(glyphs[j - 1], False)
                end = log(c) if j in spaces else log(1 - c)
            if end is None: continue
            for (a, cut), prior in W.readings(glyphs[i:j], k, q):
                c = None if cut is None or cut < 0 else chance(glyphs[i + cut - 1], True)
                if inside:
                    if c is None or i + cut != inside[0] or not c: continue
                    middle = math.log(c)
                else:
                    middle = 0.0 if c is None else log(1 - c)
                    if middle is None: continue
                letters = a.translate(F.NORM)
                for ctx, (v, got) in at[i].items():
                    p, c2 = R.lp(ctx, letters)
                    total = v + p + prior + middle + end
                    if c2 not in at[j] or total > at[j][c2][0]: at[j][c2] = total, got + a
    return max(at[-1].values())[1] if at[-1] else None


def read_line(line, q):
    glyphs, spaces, n = tuple(g for w in line for g in w), set(), 0
    for w in line[:-1]:
        n += len(w); spaces.add(n)
    got = decode(glyphs, spaces, q, False)
    if got is None:
        W.COUNT["lines needing skips"] += 1
        got = decode(glyphs, spaces, q, True)
    return got or ""


def recover(X, truth, L, ds):
    got, want, n = [], [], 0
    W.COUNT["lines needing skips"] = 0
    for i, pg in enumerate(X):
        ds[M.QUIRES[L][i]].use()
        for para in pg:
            for ln in para:
                got.append(read_line(ln, F.Q[L]))
                want.append("".join(truth[n:n + len(ln)])); n += len(ln)
    assert n == len(truth)
    return F.share_right(got, want)


def generate(arm, L, a, b, seed):
    PEN.update(arm=arm, a=a, b=b); K.EDGE = True; M.DESKS.clear()
    return C.gen(L, T.CELL["h"], T.CELL["r"], 0, seed)


def stem(job):
    kind, arm, L, a, b, seed = job
    if kind == "grid": return OUT / "grid" / f"{arm}_f{round(a * 100):03d}_o{round(b * 100):03d}_{L}_seed{seed}"
    return (OUT if arm == "half" else OUT / arm) / f"{L}_seed{seed}"


def write(job):
    kind, arm, L, a, b, seed = job
    try: X, truth = generate(arm, L, a, b, seed)
    except RuntimeError as e: return job, None, {"undecodable": str(e)}
    pen = {**W.COUNT, "tokens": sum(W.SIZES.values()),
           "four or more": sum(v for k, v in W.SIZES.items() if k >= 4) / sum(W.SIZES.values()),
           "half units": {str(k): v for k, v in sorted(W.SIZES.items())}, "ends": dict(ENDS)}
    ds, count = M.desks("revise", L, T.CELL["r"], seed)
    p = stem(job)
    Path(f"{p}.lines.jsonl").write_text(F.dump(X)); Path(f"{p}.layout.json").write_text(S22.layout(X))
    rec = recover(X, truth, L, ds)
    return job, X, {"recovered": rec, "lines needing skips": W.COUNT["lines needing skips"], "pen": pen, "shared": S22.shared(ds),
                    "edges_changed": sum(K.ends(s) != K.ends(M.BASE[c]) for d in ds for c, s in d.G.items()), **count}


def score(item):
    job, X = item
    x = W.measure(X, job[2])
    x["misses"] = T.T448.misses(x["t448"], T.VOY[job[2]]["t448"])
    return job, x


def say(*lines):
    md.extend(lines); (OUT / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(lines), flush=True)


def key(job): return "|".join(map(str, job))


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    C.setup(); K.T8.edits = K.edits; F.place = place
    OUT = U.OUT; RES = HERE.parent / "results"
    for d in ("grid", "cell"): (OUT / d).mkdir(parents=True, exist_ok=True)
    res = {"runs": {}, "arms": {}}

    def dump(): (OUT / "t546.json").write_text(json.dumps(res, indent=1) + "\n")

    def stop(verdict):
        res["verdict"] = verdict; dump(); print("verdict:", verdict, flush=True); sys.exit()

    say("## T546 controls", "", "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.", "")
    # final set, from the Voynich B words
    words = SC.words(SC.structure("B"))
    total, last = collections.Counter(g for w in words for g in w), collections.Counter(w[-1] for w in words)
    FINAL.update(g for g in total if 2 * last[g] >= total[g])
    res["final"] = {g: [last[g], total[g]] for g in sorted(FINAL)}
    c0 = FINAL == set("ynrlmgbu")
    say(f"0. Final set from {len(words):,} Voynich B words: {' '.join(sorted(FINAL))} ({'as planned' if c0 else 'DIFFERS FROM PLAN'}).")

    def against(name, X):
        return [F.dump(X) == (RES / f"{name}.lines.jsonl").read_text(), S22.layout(X) == (RES / f"{name}.layout.json").read_text()]

    said = lambda s: f"lines {'byte-identical' if s[0] else 'DIFFER'}, layout {'byte-identical' if s[1] else 'DIFFERS'}"
    X, truth = generate("cell", "B", 1.0, 1.0, 630)
    same = against("t539/B_seed630", X)
    got = recover(X, truth, "B", M.desks("revise", "B", T.CELL["r"], 630)[0])
    res["control_t539"] = {"identical": same, "recovered": got}
    c1 = all(same) and got >= BAR
    say(f"1. p_f = p_o = 1, meeting point closed, against T539 B seed 630: {said(same)}; reader {got:.2%}.")
    X = generate("half", "B", 1.0, 1.0, 630)[0]
    literal = against("t539/B_seed630", X)
    res["control_literal"] = literal
    say(f"2. p_f = p_o = 1 at the meeting point too (the issue's control, half arm): {said(literal)} (expected to differ).")
    old = json.load(open(RES / "t544/t544.json"))["runs"]
    res["control_t544"] = {}
    c3 = True
    for L in "BA":
        X, truth = generate("off", L, .85, .1, 660)
        same = against(f"t544/{L}_seed660", X)
        got, was = recover(X, truth, L, M.desks("revise", L, T.CELL["r"], 660)[0]), old[f"verdict|{L}|0.85|0.1|660"]["recovered"]
        res["control_t544"][L] = {"identical": same, "recovered": got, "t544": was}
        c3 &= all(same) and got == was and got >= BAR
        say(f"3. Glyph rule off, p_w .85, p_h .1, against T544 {L} seed 660: {said(same)}; reader {got:.4%}, T544's {was:.4%}.")
    res["slot_controls"] = SLOT.controls()
    say("4. T518 classifier controls:", *(f"   - {x.strip()}" for x in SLOT.md[-3:]))
    voy = {L: [ln for pg in SC.structure(L) for para in pg for ln in para] for L in "AB"}
    ratio = {L: J.ratio_of(SC.words(SC.structure(L))) for L in "AB"}
    join = {L: W.regular_join(SC.structure(L)) for L in "AB"}
    c4 = (round(ratio["A"]["ratio"], 2), round(ratio["B"]["ratio"], 2)) == (.95, 1.09)
    c4b = (round(100 * join["A"], 1), round(100 * join["B"], 1)) == (8.2, 6.8)
    say(f"   T529 ratio on the Voynich: A {ratio['A']['ratio']:.2f}, B {ratio['B']['ratio']:.2f} ({'pass' if c4 else 'FAIL'})",
        f"   Adjacent pairs joining regular, Voynich: A {join['A']:.1%}, B {join['B']:.1%} ({'pass' if c4b else 'FAIL'})")
    if not (c0 and c1 and c3 and res["slot_controls"] and c4 and c4b): stop("control-failed")

    for L in "AB":
        T.VOY[L] = {"words": SC.words(SC.structure(L))}
        slot = SLOT.score(T.VOY[L]["words"])
        m = R.measure(U.V[L])
        T.VOY[L].update(t448=m["t448"], near=m["near"], split=C.joins(SC.words(U.V[L]))[1], gates=C.D9.gate_measures(N.flat(U.V[L])),
                        tok_R=slot["tok_R"], typ_R=slot["typ_R"], t529=ratio[L], join=join[L])
    res["voynich"] = {L: {k: v for k, v in x.items() if k != "words"} for L, x in T.VOY.items()}
    pool = multiprocessing.get_context("fork").Pool(2)  # forked after VOY and FINAL are set
    run = lambda j: res["runs"][key(j)]

    def batch(jobs):
        texts = {}
        for j, X, x in pool.imap_unordered(write, jobs, 1):
            texts[j] = X; res["runs"][key(j)] = x; dump()
            print("wrote", j, x.get("undecodable") or (round(x["recovered"], 4), x["lines needing skips"]), flush=True)
        say("", "| Kind | Arm | Section | p_f | p_o | Seed | Recovered | Lines read with skips | Shared | Edges changed | Written words | 4+ half-units | Pairs split |",
            "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
            *(f"| {k} | {m} | {L} | {a} | {b} | {s} | " + ("undecodable |" if "undecodable" in (x := run((k, m, L, a, b, s))) else
              f"{x['recovered']:.2%} | {x['lines needing skips']} | {x['shared']} | {x['edges_changed']} | {x['pen']['tokens']:,} | "
              f"{x['pen']['four or more']:.1%} | {x['pen'].get('pair split', 0):,} |") for k, m, L, a, b, s in jobs))
        if any("undecodable" in run(j) or run(j)["shared"] or run(j)["edges_changed"] for j in jobs): stop("control-failed")
        return texts

    def scored(texts):
        for j, x in pool.imap_unordered(score, list(texts.items()), 1):
            run(j).update(x); dump()
            print("scored", j, len(x["misses"]), x["misses"], round(x["split"], 3), round(x["gates"]["single"], 3),
                  round(x["gates"]["edge"], 3), flush=True)

    fit = [("grid", m, "B", a, b, s) for m in ARMS for a, b in CELLS for s in FIT]
    scored(batch(fit))
    v = T.VOY["B"]["split"]
    for arm in ARMS:
        A = res["arms"][arm] = {}
        runs = lambda c: [run(("grid", arm, "B", *c, s)) for s in FIT]
        miss = {c: statistics.median(len(x["misses"]) for x in runs(c)) for c in CELLS}
        med = {c: statistics.median(x["split"] for x in runs(c)) for c in CELLS}
        passing = [c for c in CELLS if all(x["recovered"] >= BAR for x in runs(c))]
        keeps = [c for c in passing if abs(med[c] - v) <= .5 * v and sum("edge" not in x["misses"] for x in runs(c)) >= 2]
        A.update(fit_misses={f"{a}|{b}": x for (a, b), x in miss.items()}, fit_split={f"{a}|{b}": x for (a, b), x in med.items()},
                 passing=passing, keeps=keeps)
        if passing: A["chosen"] = min(passing, key=lambda c: (miss[c], abs(med[c] - v), -c[0], c[1]))
        say("", f"Arm {arm}: cells with all three readings at 99% or more: {passing}; with split share within 50% and edge in band "
            f"on 2 of 3: {keeps}; chosen: {A.get('chosen')}.")
        dump()

    ver = [("verdict", m, L, *res["arms"][m]["chosen"], s) for m in ARMS if "chosen" in res["arms"][m] for L in "BA" for s in SEEDS]
    texts = batch(ver)
    low = {j[1] for j in ver if run(j)["recovered"] < BAR}
    say("", f"Arms with a verdict text read under 99%: {sorted(low) or 'none'}")
    scored({j: X for j, X in texts.items() if j[1] not in low})

    for arm in ARMS:
        A = res["arms"][arm]
        if "chosen" not in A: A["verdict"] = "refuted"; continue
        if arm in low: A["verdict"] = "control-failed"; continue
        checks = {}
        for L in "BA":
            V, xs = T.VOY[L], [run(("verdict", arm, L, *A["chosen"], s)) for s in SEEDS]
            five = lambda g: statistics.median(map(g, xs))
            split, single, miss = five(lambda x: x["split"]), five(lambda x: x["gates"]["single"]), five(lambda x: len(x["misses"]))
            edge, rr = (sum(k not in x["misses"] for x in xs) for k in ("edge", "R"))
            checks[L] = {"split": split, "single": single, "edge": edge, "R": rr, "misses": miss,
                         "split_ok": abs(split - V["split"]) <= .25 * V["split"],
                         "single_ok": abs(single - V["gates"]["single"]) <= .10 * V["gates"]["single"],
                         "edge_ok": edge >= 4, "R_ok": rr >= 4, "misses_ok": miss <= {"B": 2, "A": 3}[L]}
        A["checks"] = checks
        favored = all(c[k] for c in checks.values() for k in ("split_ok", "single_ok", "edge_ok", "R_ok", "misses_ok"))
        A["verdict"] = "favored" if favored else "refuted" if not A["keeps"] else "undecided"
    for arm in ARMS: say(f"Verdict, {arm} arm: {res['arms'][arm]['verdict']}")
    stop(res["arms"]["half"]["verdict"])
