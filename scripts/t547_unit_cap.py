"""T547: T544's scribe never joins more than k half-word units. Plan: results/t547/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t547_unit_cap.py REPO BIBLES WORK DL OUTDIR SLOTDL"""
import collections, json, multiprocessing, os, random, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t544_unit_spaces as B  # noqa: E402

T, C, K, M, N, U, R, SC, S22, SLOT, J, F, P = B.T, B.C, B.K, B.M, B.N, B.U, B.R, B.SC, B.S22, B.SLOT, B.J, B.F, B.P
CELL, CAPS, SEEDS = (.85, .1), (2, 3), range(690, 695)
FIT, BAR = B.FIT, B.BAR
CAP = {"k": 0}  # 0 is unbounded
HALF = collections.Counter()  # written words by half-units, a whole word counting 2
md = []


def words_expected(units, k, pw, ph):
    """Written words the pen rule gives these units, on average."""
    state, total = {0: 1.0}, 0.0
    for u in units:
        for s, p in ((2, pw),) if len(u) == 1 else ((1, ph), (1, pw)):
            after = collections.defaultdict(float)
            for c, q in state.items():
                new = not c or c + s > k
                total += q * new
                c2 = s if new else c + s
                after[0] += q * (p if c2 < k else 1.0)
                if c2 < k: after[c2] += q * (1 - p)
            state = after
    return total


def place(units, q, seed, f):
    """B.place with the pen forced up once the word under it holds k half-units."""
    pw, ph, k_max = B.PEN["w"], B.PEN["h"], CAP["k"] or 10**9
    s = N.stream(units, "tab", q)
    uni = sum(len(u) == 1 for u in units)
    spaces = words_expected(units, CAP["k"], pw, ph) if CAP["k"] else uni * pw + (len(units) - uni) * (ph + pw)
    scale = SC.mean_len(s[:20000]) / F.VM_[0] * (len(units) / spaces)
    sc, pen = N.Scribe("tab", q, seed), random.Random(f"pen {seed}")
    sc.coin = random.Random(f"near {seed}")
    Out, truth, i, last = [], [], 0, None
    B.COUNT.clear(); B.SIZES.clear(); HALF.clear()
    for sk in F.SK_[0]:
        pg = []
        sc.hist = collections.deque(maxlen=P.W)
        for n, w in sk:
            lines, cur, size, half, cl, count, down = [], [], [], [], 0, 0, False
            while True:
                if down and i < len(units) and len(units[i]) == 1 and half[-1] + 2 > k_max:
                    down = False; B.COUNT["forced before a whole word"] += 1
                if count >= n and not down: break
                if i == len(units): raise RuntimeError("plaintext used up")
                u = units[i]; i += 1
                if not cur: last = None
                x = N.glyphs(sc.word(u, last))
                if not down and cur and cl + len(x) > w * scale:
                    lines.append(cur); B.SIZES.update(size); HALF.update(half); cur, size, half, cl = [], [], [], 0
                    x = N.glyphs(sc.word(u, None))
                m = B.halves(u, x) if len(u) == 2 else None
                parts = [(x, u, pw, 2)] if m is None else [(x[:m], u, ph, 1), (x[m:], "", pw, 1)]
                for n_part, (part, letters, p, weight) in enumerate(parts):
                    if down and half[-1] + weight > k_max: down = False
                    if down:
                        cur[-1] += part; truth[-1] += letters; size[-1] += 1; half[-1] += weight; B.COUNT["no space"] += 1
                    else:
                        cur.append(part); truth.append(letters); size.append(1); half.append(weight); count += 1
                        B.COUNT["pair split"] += bool(n_part)
                    down = not pen.random() < p
                    if down and half[-1] >= k_max: down = False; B.COUNT["forced"] += 1
                sc.hist.append(x)
                cl += len(x); last = x[-1]
            lines.append(cur); B.SIZES.update(size); HALF.update(half); pg.append(lines)
        Out.append(pg)
    return Out, truth


def generate(L, seed, k):
    CAP["k"] = k
    return B.generate(L, seed, *CELL)


def stem(job):
    arm, L, k, seed = job
    return OUT / f"{L}_seed{seed}" if arm == "verdict" else OUT / "grid" / f"k{k}_{L}_seed{seed}"


def pen_counts():
    n = sum(HALF.values())
    return {**B.COUNT, "tokens": n, "half units": {str(a): b for a, b in sorted(HALF.items())},
            "pieces": {str(a): b for a, b in sorted(B.SIZES.items())}}


def write(job):
    arm, L, k, seed = job
    try: X, truth = generate(L, seed, k)
    except RuntimeError as e: return job, None, {"undecodable": str(e)}
    pen = pen_counts()
    ds, count = M.desks("revise", L, T.CELL["r"], seed)
    p = stem(job)
    Path(f"{p}.lines.jsonl").write_text(F.dump(X)); Path(f"{p}.layout.json").write_text(S22.layout(X))
    rec = B.recover(X, truth, L, ds, *CELL)
    return job, X, {"recovered": rec, "lines needing skips": B.COUNT["lines needing skips"], "pen": pen,
                    "over cap": sum(v for n, v in HALF.items() if n > k), "shared": S22.shared(ds),
                    "edges_changed": sum(K.ends(s) != K.ends(M.BASE[c]) for d in ds for c, s in d.G.items()), **count}


def reference(job):
    """T544's own seeds, regenerated to count half-units."""
    L, seed = job
    X, _ = generate(L, seed, 0)
    return job, F.dump(X) == (RES / f"t544/{L}_seed{seed}.lines.jsonl").read_text(), pen_counts()


def score(item):
    job, X = item
    x = B.measure(X, job[1])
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

    def dump(): (OUT / "t547.json").write_text(json.dumps(res, indent=1) + "\n")

    def stop(verdict):
        res["verdict"] = verdict; dump(); print("verdict:", verdict, flush=True); sys.exit()

    say("## T547 controls", "", "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.", "")
    X, truth = generate("B", 660, 0)
    same = [F.dump(X) == (RES / "t544/B_seed660.lines.jsonl").read_text(), S22.layout(X) == (RES / "t544/B_seed660.layout.json").read_text()]
    res["reproduced"] = same
    ds = M.desks("revise", "B", T.CELL["r"], 660)[0]
    base = B.recover(X, truth, "B", ds, *CELL)
    say(f"1. k unbounded against T544 B seed 660: lines {'byte-identical' if same[0] else 'DIFFER'}, "
        f"layout {'byte-identical' if same[1] else 'DIFFERS'}; reader {base:.2%} (T544 reported 99.30%).")
    res["slot_controls"] = SLOT.controls()
    say("2. T518 classifier controls:", *(f"   - {x.strip()}" for x in SLOT.md[-3:]))
    ratio = {L: J.ratio_of(SC.words(SC.structure(L))) for L in "AB"}
    join = {L: B.regular_join(SC.structure(L)) for L in "AB"}
    c3 = (round(ratio["A"]["ratio"], 2), round(ratio["B"]["ratio"], 2)) == (.95, 1.09)
    c4 = (round(100 * join["A"], 1), round(100 * join["B"], 1)) == (8.2, 6.8)
    say(f"3. T529 ratio on the Voynich: A {ratio['A']['ratio']:.2f}, B {ratio['B']['ratio']:.2f} ({'pass' if c3 else 'FAIL'})",
        f"4. Adjacent pairs joining regular, Voynich: A {join['A']:.1%}, B {join['B']:.1%} ({'pass' if c4 else 'FAIL'})")
    res["control_reader"] = {}
    for k in CAPS:
        X, truth = generate("B", 630, k)
        over = sum(v for n, v in HALF.items() if n > k)
        got = B.recover(X, truth, "B", M.desks("revise", "B", T.CELL["r"], 630)[0], *CELL)
        res["control_reader"][str(k)] = {"recovered": got, "over cap": over}
        say(f"5. Reader on the control text, k {k}: {got:.2%} ({'pass' if got >= BAR else 'FAIL'}); words over the cap: {over}.")
    c5 = all(x["recovered"] >= BAR and not x["over cap"] for x in res["control_reader"].values())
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

    res["t544"] = {}
    for (L, s), equal, pen in pool.map(reference, [(L, s) for L in "BA" for s in B.SEEDS], 1):
        res["t544"][f"{L}|{s}"] = {"equal": equal, "pen": pen}
    say(f"   T544's ten verdict texts regenerated to count half-units, identical: {all(x['equal'] for x in res['t544'].values())}.")
    if not all(x["equal"] for x in res["t544"].values()): stop("control-failed")

    def batch(jobs):
        texts = {}
        for j, X, x in pool.imap_unordered(write, jobs, 1):
            texts[j] = X; res["runs"][key(j)] = x; dump()
            print("wrote", j, x.get("undecodable") or (round(x["recovered"], 4), x["lines needing skips"], x["pen"]), flush=True)
        say("", "| Arm | Section | k | Seed | Recovered | Lines read with skips | Over cap | Shared | Edges changed |",
            "|---|---|---:|---:|---:|---:|---:|---:|---:|",
            *(f"| {a} | {L} | {k} | {s} | " + ("undecodable |" if "undecodable" in (x := run((a, L, k, s))) else
              f"{x['recovered']:.2%} | {x['lines needing skips']} | {x['over cap']} | {x['shared']} | {x['edges_changed']} |")
              for a, L, k, s in jobs))
        if any("undecodable" in run(j) or run(j)["over cap"] or run(j)["shared"] or run(j)["edges_changed"] for j in jobs):
            stop("control-failed")
        return texts

    def scored(texts):
        for j, x in pool.imap_unordered(score, list(texts.items()), 1):
            run(j).update(x); dump()
            print("scored", j, len(x["misses"]), x["misses"], round(x["split"], 3), round(x["gates"]["single"], 3),
                  round(x["t448"]["types"]), round(x["t448"]["CV"], 3), flush=True)

    fit = [("grid", "B", k, s) for k in CAPS for s in FIT]
    scored(batch(fit))
    V = T.VOY["B"]
    fitmed = lambda k, g: statistics.median(g(run(("grid", "B", k, s))) for s in FIT)
    res["fit"] = {str(k): {"split": fitmed(k, lambda x: x["split"]), "types": fitmed(k, lambda x: x["t448"]["types"])} for k in CAPS}
    readable = [k for k in CAPS if all(run(("grid", "B", k, s))["recovered"] >= BAR for s in FIT)]
    eligible = [k for k in readable if abs(res["fit"][str(k)]["split"] - V["split"]) <= .25 * V["split"]]
    near = [k for k in readable if abs(res["fit"][str(k)]["types"] - V["t448"]["types"]) <= .25 * V["t448"]["types"]]
    res.update(readable=readable, eligible=eligible, types_within_quarter=near)
    say("", f"Caps with all three readings at 99% or more: {readable}. Eligible (split share within 25%): {eligible}. "
        f"With types per 10k within 25%: {near}.")
    if not readable: stop("control-failed")
    best = min(eligible or readable, key=lambda k: (abs(res["fit"][str(k)]["types"] - V["t448"]["types"]), -k))
    res["chosen"] = best; dump()
    print("chosen k", best, res["fit"], flush=True)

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
    stop("favored" if favored else "refuted" if not near else "undecided")
