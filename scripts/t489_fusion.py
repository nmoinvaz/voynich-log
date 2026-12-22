"""T489: cipher words run together now and then. Plan: results/t489/plan.md.
Usage: t489_fusion.py REPO BIBLES WORK DL OUTDIR"""
import collections, csv, difflib, json, math, multiprocessing, random, re, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mx, vx  # noqa: E402
import t466_unfitted as U  # noqa: E402
from t252_joins import joins  # noqa: E402

N, T448, SC = U.N, U.T448, U.SC
CHART, M, Q = "r2", .25, {"A": .5, "B": .7}
FS, SEEDS = [0, .03, .06, .09, .12, .18], range(1, 6)
ONE, TWO = 17 / 36, 19 / 36
CLOSER = re.compile(r"(?:[ao]?i*[nrlmsg]|y)$")
NORM = str.maketrans("jv", "iu")


def place(units, q, seed, f):
    """N.place with fresh cards at line starts and words run together at rate f; returns text and true letters per token."""
    s = N.stream(units, "tab", q); scale = SC.mean_len(s[:20000]) / VM_[0] / (1 - f)
    sc, join = N.Scribe("tab", q) if seed is None else N.Scribe("tab", q, seed), random.Random(f"fuse {seed}")
    T, truth, i, last = [], [], 0, None
    for sk in SK_[0]:
        pg = []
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
                    cur[-1] += x; truth[-1] += u
                else:
                    if cur and cl + len(x) > w * scale:
                        lines.append(cur); cur, cl = [], 0
                        x = N.glyphs(sc.word(u, None))
                    cur.append(x); truth.append(u); count += 1
                cl += len(x); last = x[-1]
            lines.append(cur); pg.append(lines)
        T.append(pg)
    return T, truth


def text(L, f, seed=None):
    N.TAB = U.CHARTS[CHART]; U.Modifying.m = M
    N.Scribe.__init__ = U.INIT if seed is None else (lambda self, c, q_, s=seed: U.INIT(self, c, q_, s))
    VM_[0], SK_[0] = U.VM[L], U.SK[L]
    return place(U.UNITS["Latin"], Q[L], seed, f)


VM_, SK_ = [None], [None]


def readings(g):
    """(letters, log chance) for a glyph tuple read as one cipher word."""
    if g in READ: return READ[g]
    s = "".join(g); out = direct(s)
    if not out and g[-1] in U.F:
        fixes = [r for r in (direct("".join(g[:-1]) + h) for h in U.F) if r]
        if len(fixes) == 1: out = [(a, p + math.log(M)) for a, p in fixes[0]]
    READ[g] = out
    return out


def direct(s):
    best = {}
    def add(a, p): best[a] = max(p, best.get(a, -1e9))
    for t, a in UNI.get(s, ()): add(a, math.log(ONE * SHARE[t]))
    for k in range(1, len(s)):
        for t, a in PRE.get(s[:k], ()):
            for t2, b in SUF.get(s[k:], ()): add(a + b, math.log(TWO * SHARE[t] * SHARE[t2]))
    return list(best.items())


def lp(ctx, letters):
    p = 0.0
    for c in letters:
        p += math.log((TRI[ctx + c] + .1) / (BI[ctx] + .1 * ALPHA)); ctx = ctx[1] + c
    return p, ctx


def read_line(line, f):
    """Most probable reading of a line: the letters of each written token."""
    states = {"  ": (0.0, ())}
    for tok in line:
        at = [dict() for _ in range(len(tok) + 1)]
        at[0] = {c: (s, path, "") for c, (s, path) in states.items()}
        for i in range(len(tok)):
            for ctx, (s, path, got) in at[i].items():
                for j in range(i + 1, min(len(tok), i + LONGEST) + 1):
                    if not f and (i or j < len(tok)): continue
                    for a, prior in readings(tok[i:j]):
                        p, c2 = lp(ctx, a.translate(NORM))
                        v = s + p + prior + (math.log(f if j < len(tok) else 1 - f) if f else 0)
                        if c2 not in at[j] or v > at[j][c2][0]: at[j][c2] = (v, path, got + a)
        if at[-1]: states = {c: (s, path + (got,)) for c, (s, path, got) in at[-1].items()}
        else: states = {c: (s, path + ("",)) for c, (s, path) in states.items()}
    return max(states.values())[1]


def plain_split(tok):
    """Reader without Latin: fewest restorations, then pieces, then most cuts after a closing glyph."""
    at = [None] * (len(tok) + 1); at[0] = ((0, 0, 0), "")
    for i in range(len(tok)):
        if at[i] is None: continue
        (mods, n, closed), got = at[i]
        for j in range(i + 1, min(len(tok), i + LONGEST) + 1):
            r = readings(tok[i:j])
            if not r: continue
            key = (mods + (not direct("".join(tok[i:j]))), n + 1, closed - bool(j < len(tok) and CLOSER.search("".join(tok[i:j]))))
            if at[j] is None or key < at[j][0]: at[j] = (key, got + max(r, key=lambda x: x[1])[0])
    return at[-1][1] if at[-1] else ""


def share_right(got, truth):
    good = tot = 0
    for r, u in zip(got, truth):
        u = u.translate(NORM); r = r.translate(NORM); tot += len(u)
        good += len(u) if r == u else sum(b.size for b in difflib.SequenceMatcher(None, r, u, autojunk=False).get_matching_blocks())
    return good / tot


def recovery(T, truth, f):
    lines = N.flat(T)
    latin = share_right([x for ln in lines for x in read_line(ln, f)], truth)
    plain = share_right([plain_split(w) for ln in lines for w in ln], truth)
    return latin, plain


def measures(T):
    r = T448.measures(T, T448.SEED); g = N.gate(T); n, split, ex = joins(SC.words(T))
    return {**g, "split": split, "cv": r["CV"], "near": r["near"], "t448": r}


def dump(T): return "".join(json.dumps([list(w) for w in ln], separators=(",", ":")) + "\n" for ln in N.flat(T))


def control(job):
    L, f, seed = job; T, truth = text(L, f, seed); latin, plain = recovery(T, truth, f)
    return job, {"latin": latin, "plain": plain}


def score(job):
    L, f, seed = job; return job, measures(text(L, f, seed)[0])


def setup():
    global UNI, PRE, SUF, SHARE, LONGEST, READ, TRI, BI, ALPHA
    U.setup()
    repo = Path(sys.argv[1]).resolve()
    UNI, PRE, SUF = ({}, {}, {})
    for r in csv.DictReader(open(repo / "voynich_20261028/controls/references/naibbe_tables.csv", encoding="utf-8-sig")):
        role, t, a = r["code"].split("_"); {"unigram": UNI, "prefix": PRE, "suffix": SUF}[role].setdefault(r["glyphs"], []).append((t, a))
    w = N.cipher.CARD_WEIGHTS[False]; SHARE = {t: k / sum(w.values()) for t, k in w.items()}
    size = lambda d: max(len(N.glyphs(s)) for s in d)
    LONGEST = max(size(UNI), size(PRE) + size(SUF)); READ = {}
    words = vx.bible("Latin")
    assert len(N.cipher.clean_line(" ".join(words[:20000]))) >= N.LETTERS
    s = N.cipher.clean_line(" ".join(words[20000:])).replace(" ", "").translate(NORM)
    TRI = collections.Counter(s[i:i + 3] for i in range(len(s) - 2)); BI = collections.Counter()
    for k, v in TRI.items(): BI[k[:2]] += v
    ALPHA = len(set(s))


if __name__ == "__main__":
    setup()
    OUT = U.OUT; RES = OUT.parent
    pool = multiprocessing.get_context("fork").Pool(2)

    # control 1: f = 0 is the base text
    old466 = json.load(open(RES / "t466/t466.json"))["A"]["r2_q050_m025"]
    old484 = {x["seed"]: x["gate"] for x in json.load(open(RES / "t484/t484.json"))["seeds"]}
    base = [("A", None, RES / "t466/r2_q050_m025_latin_A.lines.jsonl", old466)]
    base += [("B", s, RES / f"t484/r2_q070_m025_seed{s:02d}_latin_B.lines.jsonl", old484[s]) for s in SEEDS]
    md = ["## T489 controls", "", "Plaintext: Latin Bible, the first 56,000 letters (Genesis).", "",
          "### 1. f = 0 against T466 (A) and T484 (B)", "", "| Layout | Seed | Text byte-identical | Gate measures equal to 1e-9 |", "|---|---:|---|---|"]
    ok = True
    for L, seed, path, o in base:
        T = text(L, 0, seed)[0]; g = N.gate(T); same = dump(T) == path.read_text(); eq = all(abs(g[k] - o[k]) < 1e-9 for k in g); ok &= same and eq
        md.append(f"| {L} | {seed or 461} | {same} | {eq} |")

    # control 2: decryption
    jobs = [(L, f, None) for L in "AB" for f in FS]
    ctl = dict(pool.map(control, jobs, 1))
    md += ["", "### 2. Plaintext letters recovered, seed 461", "", "| f | A | B | A, no Latin | B, no Latin |", "|---:|---:|---:|---:|---:|"]
    md += [f"| {f:.2f} | {ctl['A', f, None]['latin']:.2%} | {ctl['B', f, None]['latin']:.2%} | {ctl['A', f, None]['plain']:.2%} | {ctl['B', f, None]['plain']:.2%} |" for f in FS]
    passed = [f for f in FS if min(ctl[L, f, None]["latin"] for L in "AB") >= .99]
    ok &= any(f > 0 for f in passed)
    md += ["", f"Rates passing: {passed}", "", f"Controls pass: {ok}"]
    (OUT / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(md), flush=True)
    if not ok: sys.exit("control-failed: nothing scored against the Voynich")

    # grid and choice of f on A
    V = {L: measures(U.V[L]) for L in "AB"}
    res = dict(pool.map(score, [(L, f, None) for L in "AB" for f in passed], 1))
    h2ok = lambda r, t: abs(r["h2c"] - t["h2c"]) <= .15 and abs(r["h2g"] - t["h2g"]) <= .15
    rel = lambda r, t, k: abs(r[k] - t[k]) / t[k]
    pool_f = [f for f in passed if h2ok(res["A", f, None], V["A"])] or passed
    best = min(pool_f, key=lambda f: (rel(res["A", f, None], V["A"], "single") + rel(res["A", f, None], V["A"], "split"), f))
    single_any = [f for f in passed if rel(res["A", f, None], V["A"], "single") <= .10]

    # verdict seeds
    seeded = [(L, f, s) for L in "AB" for f in sorted({0, best}) for s in SEEDS]
    sctl = dict(pool.map(control, seeded, 1)); S = dict(pool.map(score, seeded, 1))
    seeds_ok = all(x["latin"] >= .99 for x in sctl.values())
    for L in "AB":
        for s in SEEDS:
            (OUT / f"{U.name(CHART, Q[L], M)}_f{round(best * 100):03d}_{L}_seed{s}.lines.jsonl").write_text(dump(text(L, best, s)[0]))

    def median(L, f):
        R = [S[L, f, s] for s in SEEDS]
        m = {k: statistics.median(r[k] for r in R) for k in ("edge", "single", "h2c", "h2g", "reset", "split", "cv", "near")}
        m["tokens"] = R[0]["tokens"]; m["misses"] = statistics.median(len(T448.misses(r["t448"], V[L]["t448"])) for r in R)
        return m

    MED = {(L, f): median(L, f) for L in "AB" for f in sorted({0, best})}
    head = "| Tokens | Edge MI excess | Singletons | Split share | h2 chars / glyphs | Line reset | Length CV | Near-repeat | T448 missed |"
    bar = "|---:" * 9 + "|"
    def row(r, L):
        miss = r["misses"] if "misses" in r else len(T448.misses(r["t448"], V[L]["t448"]))
        return (f"{r['tokens']:,} | {r['edge']:+.3f} | {r['single']:.1%} | {r['split']:.1%} | {r['h2c']:.3f} / {r['h2g']:.3f} | {r['reset']:.2f} | "
                f"{r['cv']:.3f} | {r['near']:+.1%} | {miss}")
    md = ["## T489: cipher words run together", "", "Plaintext: Latin Bible, the first 56,000 letters (Genesis)."]
    for L in "AB":
        md += ["", f"### Grid, layout {L}, seed 461", "", "| f " + head, "|---" + bar, f"| Voynich {L} | {row(V[L], L).rsplit('|', 1)[0]}| - |"]
        md += [f"| {f:.2f} | {row(res[L, f, None], L)} |" for f in passed]
    md += ["", f"Chosen on A: f = {best:.2f}", "", "### Medians of seeds 1 to 5", "", "| Layout, f " + head, "|---" + bar]
    for L in "AB":
        md.append(f"| Voynich {L} | {row(V[L], L).rsplit('|', 1)[0]}| - |")
        md += [f"| {L}, {f:.2f} | {row(MED[L, f], L)} |" for f in sorted({0, best})]
    md += ["", "Recovery at the chosen f, seeds 1 to 5: " + ", ".join(f"{L} {min(sctl[L, best, s]['latin'] for s in SEEDS):.2%} (min)" for L in "AB")]
    md += ["", f"### T448 traits at f = {best:.2f}, median of five seeds", "", "| Trait | Voynich A | Cipher A | Seeds A | Voynich B | Cipher B | Seeds B |", "|---|" + "---:|" * 6]
    for k in T448.KEYS:
        cells = []
        for L in "AB":
            R = [S[L, best, s]["t448"] for s in SEEDS]; xs = [r[k] for r in R]
            m = tuple(statistics.median(x[i] for x in xs) for i in (0, 1)) if k == "drift" else statistics.median(xs)
            cells += [T448.fmt(k, V[L]["t448"][k]), T448.fmt(k, m), f"{sum(SC.match(k, x, V[L]['t448'][k]) for x in xs)}/5"]
        md.append(f"| {SC.LABEL[k]} | " + " | ".join(cells) + " |")
    b, z, t = MED["B", best], MED["B", 0], V["B"]
    checks = {"singletons within 10%": rel(b, t, "single") <= .10, "split share within 25%": rel(b, t, "split") <= .25,
              "h2 in band": h2ok(b, t), "T448 misses not above f = 0": b["misses"] <= z["misses"]}
    verdict = "control-failed" if not seeds_ok else "refuted" if not single_any else "favored" if all(checks.values()) else "undecided"
    md += ["", "## Verdict", "", f"- Rates with A singletons within 10% of Voynich: {single_any or 'none'}",
           f"- B at f = {best:.2f}: " + "; ".join(f"{k}: {'yes' if v else 'no'}" for k, v in checks.items()), f"- Verdict: {verdict}"]
    (OUT / "t489.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
    drop = lambda r: {k: v for k, v in r.items() if k != "t448"}
    json.dump({"voynich": {L: drop(V[L]) for L in "AB"}, "grid": {f"{L}|{f}": drop(res[L, f, None]) for L in "AB" for f in passed},
               "median": {f"{L}|{f}": r for (L, f), r in MED.items()}, "seeds": {f"{L}|{f}|{s}": drop(r) for (L, f, s), r in S.items()},
               "control": {f"{L}|{f}|{s or 461}": {k: r[k] for k in ("latin", "plain")} for (L, f, s), r in {**ctl, **sctl}.items()},
               "best": best, "checks": checks, "verdict": verdict}, open(OUT / "t489.json", "w"), indent=1)
