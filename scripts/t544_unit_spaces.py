"""T544: the cipher scribe lifts his pen between half-word units. Plan: results/t544/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t544_unit_spaces.py REPO BIBLES WORK DL OUTDIR SLOTDL"""
import collections, json, math, multiprocessing, os, random, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t541_regular_joins as J  # noqa: E402

T, C, K, M, N, U, R, SC, S22, SLOT, F, H, P = J.T, J.C, J.K, J.M, J.N, J.U, J.R, J.SC, J.S22, J.SLOT, J.F, J.H, J.P
CELLS = [(pw, ph) for pw in (.85, .7) for ph in (.1, .2)]
FIT, SEEDS, BAR = range(480, 483), range(660, 665), .99
PEN = {"w": 1.0, "h": 0.0}
COUNT, SIZES = collections.Counter(), collections.Counter()
SKIP = -60.0
md = []


def halves(unit, x):
    """Glyph index where the suffix half of a pair's spelling begins, on the tables on the desk; None if inside a glyph."""
    exact, changed = [], []
    for k in range(1, len(x)):
        if not any(a == unit[0] for _, a in F.PRE.get("".join(x[:k]), ())): continue
        if any(a == unit[1] for _, a in F.SUF.get("".join(x[k:]), ())): exact.append(k)
        elif any(a == unit[1] for h in U.F for _, a in F.SUF.get("".join(x[k:-1]) + h, ())): changed.append(k)
    found = exact or changed
    COUNT["several meeting points"] += len(found) > 1
    COUNT["no meeting point"] += not found
    return found[0] if found else None


def place(units, q, seed, f):
    """t521.place at f 0, with the pen lifted after each half-word unit by chance."""
    pw, ph = PEN["w"], PEN["h"]
    s = N.stream(units, "tab", q)
    uni = sum(len(u) == 1 for u in units)
    spaces = uni * pw + (len(units) - uni) * (ph + pw)
    scale = SC.mean_len(s[:20000]) / F.VM_[0] * (len(units) / spaces)
    sc, pen = N.Scribe("tab", q, seed), random.Random(f"pen {seed}")
    sc.coin = random.Random(f"near {seed}")
    Out, truth, i, last = [], [], 0, None
    COUNT.clear(); SIZES.clear()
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
                    lines.append(cur); SIZES.update(size); cur, size, cl = [], [], 0
                    x = N.glyphs(sc.word(u, None))
                k = halves(u, x) if len(u) == 2 else None
                parts = [(x, u, pw)] if k is None else [(x[:k], u, ph), (x[k:], "", pw)]
                for n_part, (part, letters, p) in enumerate(parts):
                    if down:
                        cur[-1] += part; truth[-1] += letters; size[-1] += 1; COUNT["no space"] += 1
                    else:
                        cur.append(part); truth.append(letters); size.append(1); count += 1
                        COUNT["pair split"] += bool(n_part)
                    down = not pen.random() < p
                sc.hist.append(x)
                cl += len(x); last = x[-1]
            lines.append(cur); SIZES.update(size); pg.append(lines)
        Out.append(pg)
    return Out, truth


def parses(s):
    """(letters, table of the first part, table of the suffix, prefix length in characters)."""
    out = [(a, t, None, None) for t, a in F.UNI.get(s, ())]
    for k in range(1, len(s)):
        for t, a in F.PRE.get(s[:k], ()):
            out += [(a + b, t, t2, k) for t2, b in F.SUF.get(s[k:], ())]
    return out


def readings(g, c, q):
    """((letters, meeting point in glyphs, or None for a whole word, or -1 inside a glyph), log chance)."""
    key = "t544", R.DECK_S, g, c, q
    if key not in R.READ:
        out, mod = parses("".join(g)), 0.0
        if not out and g[-1] in U.F:
            fixes = [r for r in (parses("".join(g[:-1]) + h) for h in U.F) if r]
            if len(fixes) == 1: out, mod = fixes[0], math.log(F.M)
        at, n = {}, 0
        for m, glyph in enumerate(g, 1):
            n += len(glyph); at[n] = m
        best = {}
        for a, t, t2, cut in out:
            p = R.SHARE[t] if c is None else q * (t == U.CHARTS[F.CHART][c]) + (1 - q) * R.SHARE[t]
            v = math.log((F.ONE if t2 is None else F.TWO * R.SHARE[t2]) * p) + mod
            k = a, None if cut is None else at.get(cut, -1)
            best[k] = max(v, best.get(k, -1e9))
        R.READ[key] = list(best.items())
    return R.READ[key]


def log(p): return math.log(p) if p > 0 else None


def decode(glyphs, spaces, q, pw, ph, skip):
    size = len(glyphs)
    at = [{} for _ in range(size + 1)]
    at[0] = {"   ": (0.0, "")}
    end_space, end_none, mid_space, mid_none = log(pw), log(1 - pw), log(ph), log(1 - ph)
    for i in range(size):
        if not at[i]: continue
        k = N.cls(glyphs[i - 1]) if i else None
        if skip:
            for ctx, (v, got) in at[i].items():
                if ctx not in at[i + 1] or v + SKIP > at[i + 1][ctx][0]: at[i + 1][ctx] = v + SKIP, got
        inside = []
        for j in range(i + 1, min(size, i + F.LONGEST) + 1):
            if j - 1 > i and j - 1 in spaces: inside.append(j - 1)
            if len(inside) > 1: break
            end = 0.0 if j == size else end_space if j in spaces else end_none
            if end is None: continue
            for (a, cut), prior in readings(glyphs[i:j], k, q):
                if inside:
                    if cut is None or cut < 0 or i + cut != inside[0] or mid_space is None: continue
                    middle = mid_space
                else:
                    middle = 0.0 if cut is None or cut < 0 else mid_none
                    if middle is None: continue
                letters = a.translate(F.NORM)
                for ctx, (v, got) in at[i].items():
                    p, c2 = R.lp(ctx, letters)
                    total = v + p + prior + middle + end
                    if c2 not in at[j] or total > at[j][c2][0]: at[j][c2] = total, got + a
    return max(at[-1].values())[1] if at[-1] else None


def read_line(line, q, pw, ph):
    """Most probable letters of a line, the dropped spaces unknown."""
    glyphs, spaces, n = tuple(g for w in line for g in w), set(), 0
    for w in line[:-1]:
        n += len(w); spaces.add(n)
    got = decode(glyphs, spaces, q, pw, ph, False)
    if got is None:
        COUNT["lines needing skips"] += 1
        got = decode(glyphs, spaces, q, pw, ph, True)
    return got or ""


def recover(X, truth, L, ds, pw, ph):
    got, want, n = [], [], 0
    COUNT["lines needing skips"] = 0
    for i, pg in enumerate(X):
        ds[M.QUIRES[L][i]].use()
        for para in pg:
            for ln in para:
                got.append(read_line(ln, F.Q[L], pw, ph))
                want.append("".join(truth[n:n + len(ln)])); n += len(ln)
    assert n == len(truth)
    return F.share_right(got, want)


def generate(L, seed, pw, ph):
    PEN.update(w=pw, h=ph); K.EDGE = True; M.DESKS.clear()
    return C.gen(L, T.CELL["h"], T.CELL["r"], 0, seed)


def stem(job):
    arm, L, pw, ph, seed = job
    return OUT / f"{L}_seed{seed}" if arm == "verdict" else OUT / "grid" / f"w{round(pw * 100):03d}_h{round(ph * 100):03d}_{L}_seed{seed}"


def regular_join(X):
    pairs = [(a, b) for ln in N.flat(X) for a, b in zip(ln, ln[1:])]
    return sum(J.regular(tuple(a) + tuple(b)) for a, b in pairs) / len(pairs)


def measure(X, L):
    x = T.measure(X, L)
    x["t529"] = J.ratio_of(SC.words(X)[:len(T.VOY[L]["words"])])
    x["join"] = regular_join(X)
    return x


def write(job):
    arm, L, pw, ph, seed = job
    try: X, truth = generate(L, seed, pw, ph)
    except RuntimeError as e: return job, None, {"undecodable": str(e)}
    pen = {**COUNT, "tokens": sum(SIZES.values()), "four or more": sum(v for k, v in SIZES.items() if k >= 4) / sum(SIZES.values()),
           "half units": {str(k): v for k, v in sorted(SIZES.items())}}
    ds, count = M.desks("revise", L, T.CELL["r"], seed)
    p = stem(job)
    Path(f"{p}.lines.jsonl").write_text(F.dump(X)); Path(f"{p}.layout.json").write_text(S22.layout(X))
    rec = recover(X, truth, L, ds, pw, ph)
    return job, X, {"recovered": rec, "lines needing skips": COUNT["lines needing skips"], "pen": pen, "shared": S22.shared(ds),
                    "edges_changed": sum(K.ends(s) != K.ends(M.BASE[c]) for d in ds for c, s in d.G.items()), **count}


def score(item):
    job, X = item
    x = measure(X, job[1])
    x["misses"] = T.T448.misses(x["t448"], T.VOY[job[1]]["t448"])
    return job, x


def say(*lines):
    md.extend(lines); (OUT / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(lines), flush=True)


def key(job): return "|".join(map(str, job))


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    C.setup(); K.T8.edits = K.edits; F.place = place
    OUT = U.OUT; (OUT / "grid").mkdir(parents=True, exist_ok=True); RES = HERE.parent / "results"
    res = {"runs": {}}

    def dump(): (OUT / "t544.json").write_text(json.dumps(res, indent=1) + "\n")

    def stop(verdict):
        res["verdict"] = verdict; dump(); print("verdict:", verdict, flush=True); sys.exit()

    say("## T544 controls", "", "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.", "")
    X, truth = generate("B", 630, 1.0, 0.0)
    same = [F.dump(X) == (RES / "t539/B_seed630.lines.jsonl").read_text(), S22.layout(X) == (RES / "t539/B_seed630.layout.json").read_text()]
    res["reproduced"] = same
    say(f"1. p_w 1, p_h 0 against T539 B seed 630: lines {'byte-identical' if same[0] else 'DIFFER'}, "
        f"layout {'byte-identical' if same[1] else 'DIFFERS'}.")
    res["slot_controls"] = SLOT.controls()
    say("2. T518 classifier controls:", *(f"   - {x.strip()}" for x in SLOT.md[-3:]))
    voy = {L: [ln for pg in SC.structure(L) for para in pg for ln in para] for L in "AB"}
    ratio = {L: J.ratio_of(SC.words(SC.structure(L))) for L in "AB"}
    join = {L: regular_join(SC.structure(L)) for L in "AB"}
    c3 = (round(ratio["A"]["ratio"], 2), round(ratio["B"]["ratio"], 2)) == (.95, 1.09)
    c4 = (round(100 * join["A"], 1), round(100 * join["B"], 1)) == (8.2, 6.8)
    say(f"3. T529 ratio on the Voynich: A {ratio['A']['ratio']:.2f}, B {ratio['B']['ratio']:.2f} ({'pass' if c3 else 'FAIL'})",
        f"4. Adjacent pairs joining regular, Voynich: A {join['A']:.1%}, B {join['B']:.1%} ({'pass' if c4 else 'FAIL'})")
    ds = M.desks("revise", "B", T.CELL["r"], 630)[0]
    res["control_reader"] = {"new": recover(X, truth, "B", ds, 1.0, 0.0), "T504": M.recover(X, truth, "B", ds)}
    c5 = res["control_reader"]["new"] >= BAR
    res["control_text"] = {"t529": J.ratio_of(SC.words(X)[:len(SC.words(SC.structure("B")))]), "join": regular_join(X)}
    say(f"5. Reader on the control text: new {res['control_reader']['new']:.2%}, T504's {res['control_reader']['T504']:.2%} "
        f"({'pass' if c5 else 'FAIL'})",
        f"   Control text: T529 ratio {res['control_text']['t529']['ratio']:.2f}, regular-join share {res['control_text']['join']:.1%}.")
    if not (all(same) and res["slot_controls"] and c3 and c4 and c5): stop("control-failed")

    for L in "AB":
        T.VOY[L] = {"words": SC.words(SC.structure(L))}
        slot = SLOT.score(T.VOY[L]["words"])
        m = R.measure(U.V[L])
        T.VOY[L].update(t448=m["t448"], near=m["near"], split=C.joins(SC.words(U.V[L]))[1], gates=C.D9.gate_measures(N.flat(U.V[L])),
                        tok_R=slot["tok_R"], typ_R=slot["typ_R"], t529=ratio[L], join=join[L])
    res["voynich"] = {L: {k: v for k, v in x.items() if k != "words"} for L, x in T.VOY.items()}
    pool = multiprocessing.get_context("fork").Pool(2)  # forked after VOY is set
    run = lambda j: res["runs"][key(j)]

    def batch(jobs):
        texts = {}
        for j, X, x in pool.imap_unordered(write, jobs, 1):
            texts[j] = X; res["runs"][key(j)] = x; dump()
            print("wrote", j, x.get("undecodable") or (round(x["recovered"], 4), x["lines needing skips"], x["pen"]), flush=True)
        say("", "| Arm | Section | p_w | p_h | Seed | Recovered | Lines read with skips | Shared | Edges changed | Written words | 4+ half-units | Pairs split |",
            "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
            *(f"| {a} | {L} | {w} | {h} | {s} | " + ("undecodable |" if "undecodable" in (x := run((a, L, w, h, s))) else
              f"{x['recovered']:.2%} | {x['lines needing skips']} | {x['shared']} | {x['edges_changed']} | {x['pen']['tokens']:,} | "
              f"{x['pen']['four or more']:.1%} | {x['pen'].get('pair split', 0):,} |") for a, L, w, h, s in jobs))
        if any("undecodable" in run(j) or run(j)["shared"] or run(j)["edges_changed"] for j in jobs): stop("control-failed")
        return texts

    def scored(texts):
        for j, x in pool.imap_unordered(score, list(texts.items()), 1):
            run(j).update(x); dump()
            print("scored", j, len(x["misses"]), x["misses"], round(x["split"], 3), round(x["gates"]["single"], 3),
                  x["t529"]["ratio"], round(x["join"], 3), flush=True)

    fit = [("grid", "B", w, h, s) for w, h in CELLS for s in FIT]
    scored(batch(fit))
    v = T.VOY["B"]["split"]
    med = {c: statistics.median(run(("grid", "B", *c, s))["split"] for s in FIT) for c in CELLS}
    passing = [c for c in CELLS if all(run(("grid", "B", *c, s))["recovered"] >= BAR for s in FIT)]
    within = [c for c in passing if abs(med[c] - v) <= .5 * v]
    res.update(fit_split={f"{w}|{h}": x for (w, h), x in med.items()}, passing=passing, within_half=within)
    say("", f"Cells with all three readings at 99% or more: {passing}. Of them with split share within 50%: {within}.")
    if not passing: stop("refuted")
    best = min(passing, key=lambda c: (abs(med[c] - v), -c[0], c[1]))
    res["chosen"] = best; dump()
    print("chosen cell", best, med, flush=True)

    ver = [("verdict", L, *best, s) for L in "BA" for s in SEEDS]
    texts = batch(ver)
    low = [j for j in ver if run(j)["recovered"] < BAR]
    say("", f"Verdict texts all read at 99% or more: {not low}")
    if low: stop("control-failed")
    scored(texts)

    five = lambda L, g: statistics.median(g(run(("verdict", L, *best, s))) for s in SEEDS)
    checks = {}
    for L in "BA":
        V = T.VOY[L]
        split, single, share = five(L, lambda x: x["split"]), five(L, lambda x: x["gates"]["single"]), five(L, lambda x: x["join"])
        rs = [run(("verdict", L, *best, s))["t529"]["ratio"] for s in SEEDS]
        r = None if None in rs else statistics.median(rs)
        miss = five(L, lambda x: len(x["misses"]))
        checks[L] = {"split": split, "single": single, "ratio": r, "join": share, "misses": miss,
                     "split_ok": abs(split - V["split"]) <= .25 * V["split"],
                     "single_ok": abs(single - V["gates"]["single"]) <= .10 * V["gates"]["single"],
                     "ratio_ok": r is not None and .8 <= r <= 1.3, "join_ok": abs(share - V["join"]) <= .25 * V["join"],
                     "misses_ok": miss <= {"B": 1, "A": 2}[L]}
    res["checks"] = checks
    favored = all(c[k] for c in checks.values() for k in ("split_ok", "single_ok", "ratio_ok", "join_ok", "misses_ok"))
    stop("favored" if favored else "refuted" if not within else "undecided")
