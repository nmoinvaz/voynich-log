"""T504: run-together words on a deck fitted to each section's common-word share. Plan: results/t504/plan.md.
Usage: t504_deck_fusion.py REPO BIBLES WORK DL OUTDIR"""
import collections, functools, json, math, multiprocessing, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import vx, gates  # noqa: E402
import t489_fusion as F  # noqa: E402
import t490_table_mix as D  # noqa: E402

U, N, T448, SC = F.U, F.N, F.T448, F.SC
FS, FIT_SEED, SEEDS = F.FS, 469, range(470, 475)
S_GRID = [i / 8 for i in range(17)] + [3]
CANDS, READ = {}, {}


def use(s):
    """Put the deck with exponent s on the desk, and tell the reader its shares."""
    global DECK_S, SHARE
    w = N.cipher.CARD_WEIGHTS[False] = D.deck("fixed", s)
    DECK_S, SHARE = s, {t: k / sum(w.values()) for t, k in w.items()}


def text(L, s, f, seed): use(s); return F.text(L, f, seed)


def parses(s):
    """(letters, table of the first or only part, table of the suffix) for a glyph string."""
    out = [(a, t, None) for t, a in F.UNI.get(s, ())]
    for k in range(1, len(s)):
        for t, a in F.PRE.get(s[:k], ()):
            out += [(a + b, t, t2) for t2, b in F.SUF.get(s[k:], ())]
    return out


def candidates(g):
    if g not in CANDS:
        out, mod = parses("".join(g)), 0.0
        if not out and g[-1] in U.F:
            fixes = [r for r in (parses("".join(g[:-1]) + h) for h in U.F) if r]
            if len(fixes) == 1: out, mod = fixes[0], math.log(F.M)
        CANDS[g] = out, mod
    return CANDS[g]


def readings(g, c, q):
    """(letters, log chance) for a glyph tuple written after a glyph of class c (None at a line start)."""
    key = DECK_S, g, c, q
    if key not in READ:
        out, mod = candidates(g); best = {}
        for a, t, t2 in out:
            p = SHARE[t] if c is None else q * (t == U.CHARTS[F.CHART][c]) + (1 - q) * SHARE[t]
            v = math.log((F.ONE if t2 is None else F.TWO * SHARE[t2]) * p) + mod
            best[a] = max(v, best.get(a, -1e9))
        READ[key] = list(best.items())
    return READ[key]


@functools.lru_cache(maxsize=None)
def step(ctx, c):
    p3 = (F.TRI[ctx[1:] + c] + .1) / (F.BI[ctx[1:]] + .1 * F.ALPHA)
    return math.log((QUAD[ctx + c] + p3) / (CTX3[ctx] + 1))


def lp(ctx, letters):
    p = 0.0
    for c in letters:
        p += step(ctx, c); ctx = ctx[1:] + c
    return p, ctx


def read_line(line, f, q):
    states, left = {"   ": (0.0, ())}, None
    for tok in line:
        at = [dict() for _ in range(len(tok) + 1)]
        at[0] = {c: (v, path, "") for c, (v, path) in states.items()}
        for i in range(len(tok)):
            if not at[i]: continue
            g = tok[i - 1] if i else left; k = None if g is None else N.cls(g)
            for ctx, (v, path, got) in at[i].items():
                for j in range(i + 1, min(len(tok), i + F.LONGEST) + 1):
                    if not f and (i or j < len(tok)): continue
                    for a, prior in readings(tok[i:j], k, q):
                        p, c2 = lp(ctx, a.translate(F.NORM))
                        w = v + p + prior + (math.log(f if j < len(tok) else 1 - f) if f else 0)
                        if c2 not in at[j] or w > at[j][c2][0]: at[j][c2] = (w, path, got + a)
        if at[-1]: states = {c: (v, path + (got,)) for c, (v, path, got) in at[-1].items()}
        else: states = {c: (v, path + ("",)) for c, (v, path) in states.items()}
        left = tok[-1]
    return max(states.values())[1]


def recovery(L, s, f, seed):
    T, truth = text(L, s, f, seed)
    return F.share_right([x for ln in N.flat(T) for x in read_line(ln, f, F.Q[L])], truth)


def cover(T):
    c = collections.Counter(SC.words(T)); return sum(v for v in c.values() if v >= 5) / sum(c.values())


def measure(T):
    lines = N.flat(T)
    return {**F.measures(T), "cover": cover(T), "h1c": gates.h1(N.chars(lines)), "h1g": gates.h1(lines)}


def control(job): return job, recovery(*job)
def fit(job): L, s = job; return job, cover(text(L, s, 0, FIT_SEED)[0])
def score(job): return job, measure(text(*job)[0])


def setup():
    global QUAD, CTX3
    F.setup()
    s = N.cipher.clean_line(" ".join(vx.bible("Latin")[20000:])).replace(" ", "").translate(F.NORM)
    QUAD = collections.Counter(s[i:i + 4] for i in range(len(s) - 3)); CTX3 = collections.Counter()
    for k, v in QUAD.items(): CTX3[k[:3]] += v


if __name__ == "__main__":
    setup()
    OUT = U.OUT; RES = OUT.parent
    pool = multiprocessing.get_context("fork").Pool(2)
    say = lambda *a: print(*a, flush=True)

    # control 1
    md = ["## T504 controls", "", "Plaintext: Latin Bible, the first 56,000 letters of `vx.bible` (Genesis on).", "",
          "### 1. Saved texts reproduced", "", "| Layout | Against | Seeds byte-identical |", "|---|---|---:|"]
    ok = True
    for L, s, f, path, nm in (("A", 0, 0, "t490/r2_q050_m025_fixed_s000_A_seed{}", "T490, s 0, f 0"),
                              ("B", 2, 0, "t490/r2_q070_m025_fixed_s200_B_seed{}", "T490, s 2, f 0"),
                              ("B", 2, .06, "t497/r2_q070_m025_fixed_s200_f006_B_seed{}", "T497, s 2, f .06")):
        same = sum(F.dump(text(L, s, f, i)[0]) == (RES / (path.format(i) + ".lines.jsonl")).read_text() for i in range(1, 6)); ok &= same == 5
        md.append(f"| {L} | {nm} | {same}/5 |")
    say("\n".join(md))
    if not ok: (OUT / "controls.md").write_text("\n".join(md) + "\n"); sys.exit("control-failed: saved texts not reproduced")
    old = dict(pool.map(control, [("B", 2, .06, i) for i in range(1, 6)], 1))
    md += ["", "New reader on T497's B f = .06 texts, seeds 1 to 5 (decides nothing): " + ", ".join(f"{v:.2%}" for v in old.values())]
    say(md[-1])

    # deck fit at f 0
    V = {L: {**measure(U.V[L])} for L in "AB"}
    cov = dict(pool.map(fit, [(L, s) for L in "AB" for s in S_GRID], 1))
    deck = {L: min(S_GRID, key=lambda s: (abs(cov[L, s] - V[L]["cover"]), s)) for L in "AB"}
    say("deck", deck)

    # control 2
    ctl = {(j[0], j[2]): v for j, v in pool.map(control, [(L, deck[L], f, FIT_SEED) for L in "AB" for f in FS], 1)}
    passed = [f for f in FS if min(ctl[L, f] for L in "AB") >= .99]
    md += ["", f"### 2. Plaintext letters recovered, seed {FIT_SEED}, fitted decks A s = {deck['A']}, B s = {deck['B']}", "",
           "| f | A | B |", "|---:|---:|---:|"] + [f"| {f:.2f} | {ctl['A', f]:.2%} | {ctl['B', f]:.2%} |" for f in FS]
    md += ["", f"Rates passing: {passed}"]
    (OUT / "controls.md").write_text("\n".join(md) + "\n"); say("\n".join(md))
    if not any(f > 0 for f in passed): sys.exit("control-failed: no fusion rate passes, nothing scored")

    # grid, f chosen on A
    grid = {(j[0], j[2]): r for j, r in pool.map(score, [(L, deck[L], f, FIT_SEED) for L in "AB" for f in FS], 1)}
    h2ok = lambda r, t: abs(r["h2c"] - t["h2c"]) <= .15 and abs(r["h2g"] - t["h2g"]) <= .15
    rel = lambda r, t, k: abs(r[k] - t[k]) / t[k]
    in_band = [f for f in passed if h2ok(grid["A", f], V["A"])] or passed
    best = min(in_band, key=lambda f: (rel(grid["A", f], V["A"], "single") + rel(grid["A", f], V["A"], "split"), f))
    say("chosen f", best)

    # verdict seeds
    rates = sorted({0, best})
    jobs = [(L, deck[L], f, i) for L in "AB" for f in rates for i in SEEDS]
    sctl = {(j[0], j[2], j[3]): v for j, v in pool.map(control, jobs, 1)}
    seeds_ok = all(v >= .99 for v in sctl.values())
    low_seeds = [f"{L} f = {f:.2f} seed {i}: {v:.2%}" for (L, f, i), v in sorted(sctl.items()) if v < .99]
    md += ["", "### 3. Verdict seeds", "", "| Layout | f | Seed | Recovered |", "|---|---:|---:|---:|"]
    md += [f"| {L} | {f:.2f} | {i} | {v:.2%} |" for (L, f, i), v in sorted(sctl.items())]
    md += ["", f"Verdict seeds all at 99% or more: {seeds_ok}"]
    (OUT / "controls.md").write_text("\n".join(md) + "\n"); say("\n".join(md))
    S = {(j[0], j[2], j[3]): r for j, r in pool.map(score, jobs, 1)}
    for L in "AB":
        for i in SEEDS:
            name = f"r2_q{round(F.Q[L] * 100):03d}_m025_fixed_s{round(deck[L] * 1000):04d}_f{round(best * 100):03d}"
            (OUT / f"{name}_{L}_seed{i}.lines.jsonl").write_text(F.dump(text(L, deck[L], best, i)[0]))

    KEYS = ("edge", "single", "h1c", "h1g", "h2c", "h2g", "reset", "split", "cover", "cv", "near")
    MED = {}
    for L in "AB":
        for f in rates:
            R = [S[L, f, i] for i in SEEDS]
            MED[L, f] = {**{k: statistics.median(r[k] for r in R) for k in KEYS}, "tokens": R[0]["tokens"],
                         "misses": statistics.median(len(T448.misses(r["t448"], V[L]["t448"])) for r in R)}

    head = "| Tokens | Edge MI excess | Singletons | Split share | 5+ | H1 chars / glyphs | h2 chars / glyphs | Line reset | Length CV | Near-repeat | T448 missed |"
    bar = "|---:" * 11 + "|"
    def row(r, L, voynich=False):
        miss = "-" if voynich else r["misses"] if "misses" in r else len(T448.misses(r["t448"], V[L]["t448"]))
        return (f"{r['tokens']:,} | {r['edge']:+.3f} | {r['single']:.1%} | {r['split']:.1%} | {r['cover']:.1%} | {r['h1c']:.3f} / {r['h1g']:.3f} | "
                f"{r['h2c']:.3f} / {r['h2g']:.3f} | {r['reset']:.2f} | {r['cv']:.3f} | {r['near']:+.1%} | {miss}")
    md = ["## T504: run-together words on fitted decks", "",
          "Plaintext: Latin Bible, the first 56,000 letters of `vx.bible` (Genesis on). 5+ = share of tokens in types used five or more times.",
          "", f"### Deck fit on the 5+ share, f = 0, seed {FIT_SEED}", "", "| s | Cards A, B | 5+ A | 5+ B |", "|---:|---|---:|---:|",
          f"| Voynich | - | {V['A']['cover']:.1%} | {V['B']['cover']:.1%} |"]
    for s in S_GRID:
        mark = "".join(f" (fit {L})" for L in "AB" if deck[L] == s)
        md.append(f"| {s}{mark} | {' '.join(map(str, D.deck('fixed', s).values()))} | {cov['A', s]:.1%} | {cov['B', s]:.1%} |")
    for L in "AB":
        md += ["", f"### Grid, layout {L}, s = {deck[L]}, seed {FIT_SEED}", "", "| f " + head, "|---" + bar, f"| Voynich {L} | {row(V[L], L, True)} |"]
        md += [f"| {f:.2f}{'' if f in passed else ' (reader < 99%)'} | {row(grid[L, f], L)} |" for f in FS]
    md += ["", f"Chosen on A: f = {best:.2f}", "", "### Medians of seeds 470 to 474", "", "| Layout, f " + head, "|---" + bar]
    for L in "AB":
        md.append(f"| Voynich {L} | {row(V[L], L, True)} |")
        md += [f"| {L}, {f:.2f} | {row(MED[L, f], L)} |" for f in rates]
    md += ["", "### B at the chosen f, each seed", "", "| Seed " + head, "|---" + bar] + [f"| {i} | {row(S['B', best, i], 'B')} |" for i in SEEDS]
    md += ["", f"### T448 traits at f = {best:.2f}, median of five seeds", "",
           "| Trait | Voynich A | Cipher A | Seeds A | Voynich B | Cipher B | Seeds B |", "|---|" + "---:|" * 6]
    for k in T448.KEYS:
        cells = []
        for L in "AB":
            xs = [S[L, best, i]["t448"][k] for i in SEEDS]
            m = tuple(statistics.median(x[n] for x in xs) for n in (0, 1)) if k == "drift" else statistics.median(xs)
            cells += [T448.fmt(k, V[L]["t448"][k]), T448.fmt(k, m), f"{sum(SC.match(k, x, V[L]['t448'][k]) for x in xs)}/5"]
        md.append(f"| {SC.LABEL[k]} | " + " | ".join(cells) + " |")
    b, t = MED["B", best], V["B"]
    checks = {"singletons within 10%": rel(b, t, "single") <= .10, "split share within 25%": rel(b, t, "split") <= .25,
              "h2 in band": h2ok(b, t), "T448 misses at most 4": b["misses"] <= 4}
    low = all(grid["B", f]["split"] < .5 * t["split"] for f in FS)
    verdict = "control-failed" if not seeds_ok else "favored" if all(checks.values()) else "refuted" if low else "undecided"
    top = max(FS, key=lambda f: grid["B", f]["split"])
    md += ["", "## Verdict", "", f"- B at f = {best:.2f}: " + "; ".join(f"{k}: {'yes' if v else 'no'}" for k, v in checks.items()),
           f"- verdict seeds under 99% recovery: {', '.join(low_seeds) or 'none'}",
           f"- highest B split share at seed {FIT_SEED}: {grid['B', top]['split']:.1%} at f = {top:.2f}; half of Voynich B's: {.5 * t['split']:.1%}",
           f"- Verdict: {verdict}"]
    (OUT / "t504.md").write_text("\n".join(md) + "\n"); say("\n".join(md))
    drop = lambda r: {k: v for k, v in r.items() if k != "t448"}
    json.dump({"voynich": {L: drop(V[L]) for L in "AB"}, "deck": deck, "cover_fit": {f"{L}|{s}": v for (L, s), v in cov.items()},
               "grid": {f"{L}|{f}": drop(r) for (L, f), r in grid.items()}, "median": {f"{L}|{f}": r for (L, f), r in MED.items()},
               "seeds": {f"{L}|{f}|{i}": drop(r) for (L, f, i), r in S.items()},
               "control": {f"{L}|{f}|{i}": v for (L, f, i), v in {**{(L, f, FIT_SEED): v for (L, f), v in ctl.items()}, **sctl}.items()},
               "passed": passed, "best": best, "checks": checks, "verdict": verdict}, open(OUT / "t504.json", "w"), indent=1)
