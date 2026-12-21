"""T419d: does the scribe size each word to a length budget, trading the closer or the free strokes against the rest of the word?
Scribe's process tested: (budget) the scribe aims at a word of about the usual width, as when filling even cells or keeping an even
rhythm; a long body then takes a short closer, and a short frame takes more e strokes or i minims to pad it out. (no budget) the
parts are chosen without regard to the word's total length. The Voynich's narrow word-length spread (Stolfi) could come from
either.
Local glyph steps also tie lengths (ched-y vs d-aiin: after d comes y), so each measure holds the local context fixed:
M1 (closer vs body): Pearson correlation of body length and closer length (glyph units; T419b split, words with a closer), excess
over closers shuffled within (page, body's last glyph), 200x; Delta and z.
M2 (strokes vs frame): correlation of e-run (or i-run) length and frame length (units outside the run; T412b units), excess over run
lengths shuffled within (page, glyph before the run, glyph after the run), 200x; Delta and z.
Natural controls (Latin, Italian, German Bible poured into the same lines): M1 with the vowel-group ending split of T419b; M2 with
the language's most doubled letter. Positive control (planted budget, on the Voynich cell's own tokens): closers (or run lengths)
first shuffled within the strata, then for each token two candidates drawn from its stratum and the one bringing the word nearer
the page's mean word length kept. Negative control: the shuffle alone.
Controls pass in a cell if the plant gives Delta <= -.05 with z <= -3 and the negative gives |z| < 2.
Rule, fixed before running, per measure and cell: "budget" if Delta <= -.05, z <= -3 and Delta is below every natural Delta in that
cell's lines; "no budget" if z > -2; else undecided. Verdict per measure and layout: the same reading in ZL and IT2a, else undecided.
Usage: t419d_length_budget.py REPO BIBLES WORK DL OUT.md"""
import collections, random, re, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402,F401
from t227_228 import bible_u  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t356_vertical_word import pour  # noqa: E402
from t392_cv_language import norm  # noqa: E402
from t412b_run_lengths import runs  # noqa: E402
from t419b_paradigms import FILES, G, split_nat, split_voy  # noqa: E402

SEED, NNULL = 4194, 200


def m1_tokens(L, split, units):
    """(page, stratum, body length, closer length, word length)."""
    out = []
    for lg, pg, ws, gaps, st, en in L:
        for w in ws:
            b, c = split(w)
            if c == "-": continue
            bu, cu = units(b), units(c)
            out.append((pg, bu[-1] if bu else "", len(bu), len(cu), len(bu) + len(cu)))
    return out


def m2_tokens(L, g):
    """(page, stratum = glyph before and after the run, frame length, run length, word length)."""
    out = []
    for pg, fr, ln, *_ in runs(L, g):
        i = fr.index("#"); s = (fr[i - 1] if i else "^", fr[i + 1] if i + 1 < len(fr) else "$")
        out.append((pg, s, len(fr) - 1, ln, len(fr) - 1 + ln))
    return out


def strat_shuffle(T, r):
    by = collections.defaultdict(list)
    for i, t in enumerate(T): by[(t[0], t[1])].append(i)
    v = [t[3] for t in T]
    for idx in by.values():
        x = [v[i] for i in idx]; r.shuffle(x)
        for i, y in zip(idx, x): v[i] = y
    return [t[:3] + (y,) for t, y in zip(T, v)]


def corr(T):
    return statistics.correlation([t[2] for t in T], [t[3] for t in T])


def test(T, r):
    o = corr(T); nul = [corr(strat_shuffle(T, r)) for _ in range(NNULL)]
    return o - statistics.mean(nul), (o - statistics.mean(nul)) / (statistics.pstdev(nul) or 1e-9)


def plant(T, r):
    S = strat_shuffle(T, r); pool = collections.defaultdict(list); tot = collections.defaultdict(list)
    for t in S: pool[(t[0], t[1])].append(t[3]); tot[t[0]].append(t[2] + t[3])
    mean = {p: statistics.mean(v) for p, v in tot.items()}; out = []
    for t in S:
        a, b = r.choice(pool[(t[0], t[1])]), r.choice(pool[(t[0], t[1])])
        out.append(t[:3] + (min((a, b), key=lambda x: abs(t[2] + x - mean[t[0]])),))
    return out


def nat_double(L):
    c = collections.Counter()
    for l in L:
        for w in l[2]:
            for m in re.finditer(r"(.)\1+", "".join(w)): c[m[1]] += 1
    return c.most_common(1)[0][0]


if __name__ == "__main__":
    repo, bib, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[5]); r = random.Random(SEED)
    LS = {k: lines(repo / f) for k, f in FILES.items()}
    nat = {lang: [w for w in (norm(x) for x in bible_u(bib, lang)) if w] for lang in ("Latin", "Italian", "German")}
    vu, nu = G.findall, list
    md = ["## T419d: a length budget inside the word?\n",
          f"Delta = correlation minus its mean under {NNULL} shuffles within the stratum (M1: page and body's last glyph; M2: page and the glyphs on each side of the run). Negative = trade-off.\n",
          "| Cell | Measure | Text | Tokens | Raw r | Delta | z |", "|---|---|---|---:|---:|---:|---:|"]
    res, ctl, crow = {}, {}, []
    for lg in "AB":
        LZ = [l for l in LS["ZL"] if l[0] == lg]; natd = collections.defaultdict(list)
        for lang, W in nat.items():
            P = pour(LZ, W)
            for meas, T in (("M1 closer vs body", m1_tokens(P, split_nat, nu)), ("M2 strokes vs frame", m2_tokens(P, nat_double(P)))):
                d, z = test(T, r); natd[meas].append(d); md.append(f"| {lg} | {meas} | {lang} | {len(T)} | {corr(T):+.3f} | {d:+.3f} | {z:+.1f} |")
        print(lg, "natural", file=sys.stderr, flush=True)
        for k in FILES:
            L = [l for l in LS[k] if l[0] == lg]
            for meas, T in (("M1 closer vs body", m1_tokens(L, split_voy, vu)), ("M2 e-run vs frame", m2_tokens(L, "e")), ("M2 i-run vs frame", m2_tokens(L, "i"))):
                pd_, pz = test(plant(T, r), r); nd, nz = test(strat_shuffle(T, r), r); ok = pd_ <= -.05 and pz <= -3 and abs(nz) < 2
                ctl[(k, lg, meas)] = ok; crow.append(f"| {k} {lg} | {meas} | {pd_:+.3f} ({pz:+.1f}) | {nd:+.3f} ({nz:+.1f}) | {'pass' if ok else 'FAIL'} |")
                d, z = test(T, r); nb = min(natd["M1 closer vs body" if meas.startswith("M1") else "M2 strokes vs frame"])
                res[(k, lg, meas)] = "budget" if d <= -.05 and z <= -3 and d < nb else "no budget" if z > -2 else "undecided"
                md.append(f"| {lg} | {meas} | Voynich {k} | {len(T)} | {corr(T):+.3f} | {d:+.3f} | {z:+.1f} |")
            print(lg, k, file=sys.stderr, flush=True)
    md += ["", "### Controls (on each Voynich cell's own tokens)", "", "| Cell | Measure | Planted budget: Delta (z) | Shuffle only: Delta (z) | Pass |", "|---|---|---|---|---|"] + crow
    out = []
    for lg in "AB":
        for meas in ("M1 closer vs body", "M2 e-run vs frame", "M2 i-run vs frame"):
            if not (ctl[("ZL", lg, meas)] and ctl[("IT", lg, meas)]): out.append(f"{lg} {meas}: control-failed"); continue
            a, b = res[("ZL", lg, meas)], res[("IT", lg, meas)]
            out.append(f"{lg} {meas}: " + (a if a == b else f"undecided (ZL {a}, IT2a {b})"))
    md.append("\nVerdict: " + "; ".join(out) + ".")
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
