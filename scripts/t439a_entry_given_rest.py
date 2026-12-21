"""T439a: with the rest of the next word fixed, does the end glyph still pick the first stroke's class?

Scribe's process. T437 (F492): the end glyph sets the class of the next word's first stroke (curve, tall gallows, other
straight), within a line. Two ways a scribe could make that. (1) A stroke rule: the pen's last stroke suggests how the
next word is entered, so whatever word comes next, its first glyph is picked by stroke class. (2) Word types: the end
glyph picks a kind of word (qo- words, ch- words, gallows-led words), and the first stroke comes with the kind. Hold the
rest of the next word fixed (the word type) and look only at which first glyph it takes: under (1) the end glyph's pull
on that choice keeps its class structure; under (2) any pull left has no class structure.

Statistic. In-line space pairs (T328 kind "space": no drawing gap between the words) of paragraph lines; end glyph e in
T430's ENDS, next word = f + R with f in T430's STARTS and R the rest (glyph string, may be empty). Conditional excess
MI of e and f given R: X = (T_obs - mean T_perm) / N, T = sum over (R, e, class) of n log n; the null permutes f within
(page, R) strata (30x), which keeps each page's mix of first glyphs per word type. X_g with glyphs, z_g its z against
the permutations. S = X_pen / X_g with T430's pen entry classes (curve: o ch sh d a y s cth ckh cph e; tall: k t p f;
other straight: q l r). p = share of 1,000 random partitions of STARTS with the same class sizes (11, 4, 3) whose S is
at least the real S (+1 smoothing). Stolfi's start classes reported too, descriptive.

Falsifier of the stroke rule within word types: S at or below the random median.
Competing mechanism: word types. The end glyph picks R, and the first stroke comes with R; the marginal T437 link is
then carried by R, and given R the pull on f has random-class structure or vanishes.

Decision rule (fixed before any Voynich number). Supported (a stroke rule acts within word types) if z_g >= 3 and
p < .01 in both ZL and IT2a. Refuted (word types carry the classes) if z_g < 3 in both, or S <= the random median in
both. Otherwise undecided.

Controls (run first, on ZL's real (page, e, R) triples, 10 runs each; strength set so the model's exact conditional MI
equals ZL's X_g, as T430 matched its controls to the real excess). Class-led: f redrawn from P(f | R) exp(b z[e][class f])
over the first glyphs seen with R (random z per end glyph and class). Identity-led: the same with z[e][f] per glyph.
Word-type: f redrawn from P(f | R) alone, so the end glyph acts only through R. Pass: class-led p < .01 in >= 9 of 10;
identity-led p < .01 in <= 1 of 10; word-type z_g < 3 in >= 9 of 10.
Specificity: Naibbe and Timm (consecutive words in 250-word pages, as T437).
Run 1 (t439a_controls_v1.md) gave p = 1/201 when X <= 0 (S undefined); p is now undefined there. Only the word-type
row's p count changed; its pass rule is on z_g.
Descriptive (Voynich phase): T437's marginal entry-class share S (no R, null within page) for the Voynich and for the
word-type synthetic, i.e. how much of T437's class link word types alone would carry.

Usage: t439a_entry_given_rest.py REPO BIBLES WORK DL OUT_DIR [controls]
"""
import collections, math, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t328_gap_junction as T  # noqa: E402
import t351_chunk_solve as C  # noqa: E402
import t430_stroke_junction as J  # noqa: E402

NPERM, NRAND, NCTL, SEED = 30, 1000, 10, 4391
STARTS, ENDS = J.STARTS, J.ENDS
PEN_E = J.PEN[1]; STO_E = J.STOLFI[1]


def cmap(part):
    lab = sorted(set(part.values())); return [lab.index(part[g]) for g in STARTS]


SIZES = sorted(collections.Counter(cmap(PEN_E)).values())


def vpairs(repo, f):
    """(stratum page, e index, f index, R) for in-line space pairs."""
    out = []
    for lg, pg, ws, gaps, st, en in T.lines(repo / "voynich_20261028/data" / f):
        for k in range(1, len(ws)):
            if gaps[k]: continue
            e, w = ws[k - 1][-1], ws[k]
            if e in J.EI and w[0] in J.SI: out.append((pg, J.EI[e], J.SI[w[0]], "".join(w[1:])))
    return out


def gpairs(repo, kind):
    out = []
    for k, pg in enumerate(C.text_pages(repo, kind)):
        for a, b in zip(pg, pg[1:]):
            if a[-1] in J.EI and b[0] in J.SI: out.append((k, J.EI[a[-1]], J.SI[b[0]], "".join(b[1:])))
    return out


def nlogn(n): return n * math.log(n) if n > 1 else 0.0


def signatures(P, rnd, cond=True):
    """Weighted cell signatures: observed weight +1, each permutation -1/NPERM. Cells keyed (R, e) if cond else e;
    null permutes f within (page, R) if cond else within page. Returns (sig weights, N, glyph T values obs and perms)."""
    key = (lambda p: (p[3], p[1])) if cond else (lambda p: p[1])
    strata = collections.defaultdict(list)
    for i, p in enumerate(P): strata[(p[0], p[3]) if cond else p[0]].append(i)
    strata = [v for v in strata.values() if len(v) > 1]
    F = [p[2] for p in P]; W = collections.Counter(); Tg = []
    for r in range(NPERM + 1):
        if r:
            F = F[:]
            for idx in strata:
                v = [F[i] for i in idx]; rnd.shuffle(v)
                for i, x in zip(idx, v): F[i] = x
        cells = collections.defaultdict(collections.Counter)
        for p, f in zip(P, F): cells[key(p)][f] += 1
        w = 1.0 if r == 0 else -1.0 / NPERM; t = 0.0
        for c in cells.values():
            if sum(c.values()) < 2: continue
            sig = tuple(sorted(c.items())); W[sig] += w; t += sum(nlogn(n) for n in c.values())
        Tg.append(t)
    return {s: w for s, w in W.items() if abs(w) > 1e-12}, len(P), Tg


def xval(W, N, cm):
    tot = 0.0
    for sig, w in W.items():
        acc = collections.defaultdict(int)
        for f, n in sig: acc[cm[f]] += n
        tot += w * sum(nlogn(n) for n in acc.values())
    return tot / N


def score(P, rnd, cond=True, part=PEN_E, nrand=NRAND):
    W, N, Tg = signatures(P, rnd, cond)
    ident = list(range(len(STARTS))); xg = xval(W, N, ident)
    sd = statistics.pstdev(Tg[1:]) or 1e-9; z = (Tg[0] - statistics.mean(Tg[1:])) / sd
    cm = cmap(part); s = xval(W, N, cm) / xg if xg > 0 else float("nan")
    sizes = sorted(collections.Counter(cm).values()); rs = []
    base = [k for k, n in enumerate(sizes) for _ in range(n)]
    for _ in range(nrand):
        m = base[:]; rnd.shuffle(m); rs.append(xval(W, N, m) / xg if xg > 0 else float("nan"))
    rs.sort()
    return dict(n=N, X=xg, z=z, S=s, med=statistics.median(rs), q99=rs[int(.99 * len(rs))],
                p=(1 + sum(x >= s for x in rs)) / (1 + len(rs)) if s == s else float("nan"))


def model(P):
    """Per R: counts of e, base P(f | R) over the first glyphs seen with R."""
    byR = collections.defaultdict(lambda: [collections.Counter(), collections.Counter()])
    for p in P: byR[p[3]][0][p[1]] += 1; byR[p[3]][1][p[2]] += 1
    return byR


def synth(P, kind, target, rnd):
    byR = model(P); N = len(P); cm = cmap(PEN_E)
    Z = [[rnd.gauss(0, 1) for _ in range(len(STARTS))] for _ in ENDS]
    zf = (lambda e, f: Z[e][cm[f]]) if kind == "class-led" else (lambda e, f: Z[e][f])

    def cond(b, R, e):
        ce, cf = byR[R]; n = sum(cf.values()); w = {f: c / n * math.exp(b * zf(e, f)) for f, c in cf.items()}; s = sum(w.values())
        return {f: x / s for f, x in w.items()}

    def exact(b):
        tot = 0.0
        for R, (ce, cf) in byR.items():
            if len(cf) < 2: continue
            nR = sum(ce.values()); cs = {e: cond(b, R, e) for e in ce}
            pbar = collections.defaultdict(float)
            for e, c in ce.items():
                for f, x in cs[e].items(): pbar[f] += c / nR * x
            tot += sum(c * sum(x * math.log(x / pbar[f]) for f, x in cs[e].items() if x > 0) for e, c in ce.items()) / N
        return tot

    b = 0.0
    if kind != "word-type":
        lo, hi = 0.0, 6.0
        for _ in range(30):
            mid = (lo + hi) / 2; lo, hi = (mid, hi) if exact(mid) < target else (lo, mid)
        b = (lo + hi) / 2
    out, cache = [], {}
    for pg, e, f, R in P:
        k = (R, e)
        if k not in cache:
            c = cond(b, R, e); cache[k] = (list(c), list(c.values()))
        fs, ws = cache[k]; out.append((pg, e, rnd.choices(fs, ws)[0], R))
    return out


def row(name, r):
    return (f"| {name} | {r['n']:,} | {r['z']:+.1f} | {r['S']:.3f} | {r['med']:.3f} | {r['q99']:.3f} | {r['p']:.4f} |")


HDR = ["| Text | Pairs | z_g | S (pen classes) | Random median | Random 99th | p |", "|---|---:|---:|---:|---:|---:|---:|"]

if __name__ == "__main__":
    repo, outd = Path(sys.argv[1]).resolve(), Path(sys.argv[5]); phase = sys.argv[6] if len(sys.argv) > 6 else "all"
    rnd = random.Random(SEED); outd.mkdir(parents=True, exist_ok=True)
    data = {v: vpairs(repo, f) for v, f in J.FILES.items()}
    md = ["## T439a: with the rest of the next word fixed, does the end glyph still pick the first stroke's class?\n",
          "In-line pairs; X = conditional excess MI of the end glyph and the next word's first glyph given the rest R; null permutes "
          "first glyphs within (page, R). S = class share of X for T430's pen entry classes; p against 1,000 random partitions of the same sizes.\n"]
    if phase == "controls":
        W, N, Tg = signatures(data["ZL"], rnd); target = xval(W, N, list(range(len(STARTS))))
        md += ["### Controls (synthetic first glyphs on ZL's real (page, end glyph, rest) triples)\n",
               "| Kind | Runs with p < .01 | Runs with z_g >= 3 | Median S | Median random median | Median X / target | Pass |", "|---|---:|---:|---:|---:|---:|---|"]
        ok = True
        for kind in ("class-led", "identity-led", "word-type"):
            rs = []
            for i in range(NCTL):
                rs.append(score(synth(data["ZL"], kind, target, rnd), rnd, nrand=200)); print(kind, i, rs[-1], file=sys.stderr, flush=True)
            hp = sum(r["p"] < .01 for r in rs); hz = sum(r["z"] >= 3 for r in rs)
            good = hp >= 9 if kind == "class-led" else hp <= 1 if kind == "identity-led" else hz <= 1
            ok &= good; med = lambda k: statistics.median(r[k] for r in rs if r[k] == r[k]) if any(r[k] == r[k] for r in rs) else float("nan")
            md.append(f"| {kind} | {hp}/{NCTL} | {hz}/{NCTL} | {med('S'):.3f} | {med('med'):.3f} | {statistics.median(r['X'] for r in rs) / target:.2f} | {'yes' if good else 'no'} |")
        md.append(f"\nControls {'pass' if ok else 'FAIL'}. Control runs use 200 random partitions each.\n")
        (outd / "t439a_controls.md").write_text("\n".join(md)); print("\n".join(md)); sys.exit()
    md += ["### Voynich and generators\n"] + HDR; res = {}
    for v, P in data.items():
        r = score(P, rnd); res[v] = r; md.append(row(f"Voynich {v}", r))
    for kind in ("naibbe", "timm"):
        md.append(row(kind.capitalize(), score(gpairs(repo, kind), rnd)))
    md += ["", "Stolfi start classes (descriptive):", ""] + HDR
    for v, P in data.items(): md.append(row(f"Voynich {v}, Stolfi", score(P, rnd, part=STO_E)))
    md += ["", "### Descriptive: T437's marginal entry-class share (no R, null within page)\n"] + HDR
    W, N, Tg = signatures(data["ZL"], rnd); target = xval(W, N, list(range(len(STARTS))))
    for v, P in data.items():
        md.append(row(f"Voynich {v}, marginal", score(P, rnd, cond=False, nrand=200)))
        wt = [score(synth(P, "word-type", target, random.Random(SEED + i)), rnd, cond=False, nrand=200) for i in range(3)]
        md.append(row(f"Word-type synthetic on {v} (median of 3)", sorted(wt, key=lambda r: r["S"])[1]))
    md.append("")
    verdict = "control-failed"
    ctl = (outd / "t439a_controls.md").read_text() if (outd / "t439a_controls.md").exists() else ""
    if "Controls pass" in ctl:
        if all(res[v]["z"] >= 3 and res[v]["p"] < .01 for v in res): verdict = "supported: a stroke rule acts within word types"
        elif all(res[v]["z"] < 3 for v in res) or all(res[v]["S"] <= res[v]["med"] for v in res): verdict = "refuted: word types carry the classes"
        else: verdict = "undecided"
    md.append(f"- Verdict by the fixed rule: **{verdict}**\n")
    (outd / "t439a.md").write_text("\n".join(md)); print("\n".join(md))
