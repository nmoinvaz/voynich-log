"""T421c: is the shared e/i stroke habit of a B page (T419c S2: r +.22 / +.20, z 3.07 / 2.96) a habit of the sitting, held through
the page? Tested on lines it did not come from: does the first half of a page predict the second half, across glyphs?
Scribe's process tested: (session habit) on a given sitting the scribe's hand runs long or short in strokes, e strokes and i minims
alike, beyond what each word fixes. A habit of the sitting lasts the whole page, so a page whose first half runs long in e runs long
in i in its second half too (and the reverse). If T419c's tie came from something inside the same lines (the same words, the same
crowded lines, a few odd lines), the two halves would not carry it across.
Falsified if: the cross-half, cross-glyph correlation is no larger than chance among pages of the same quire, layout, hand and
illustration type, while a planted sitting habit of T419c's size is found.
Tokens: T412b run units (words with exactly one run of the glyph; length 1-4+), from paragraph lines (t328). Pages are folio sides
(T419c's unit). Each page's lines, in order, are split into a first half (n // 2 lines) and a second half (the rest). Residual =
run length minus the mean length of the token's frame over the layout. Half residual = mean residual, halves with >= 5 tokens.
Statistic X = mean of r(e first half, i second half) and r(i first half, e second half) over pages with all four half residuals.
Null: the second halves (e and i together) permuted among pages of the same quire, layout, hand ($H) and illustration type ($I),
2000x; z = (X - null mean) / null SD.
Controls, per layout and transcription (50 draws each), built on data that keep each glyph's own page drift but break the e-i link:
 - negative: the i tokens' pages permuted among pages of the same stratum (e left as written); X's z must stay under 2 in >= 90%.
 - positive (a sitting habit of T419c's size): the negative plus, on each page, one direction (+1 or -1 stroke) applied to a share s
   of both its e and i runs (lengths kept in 1-4). s is calibrated on B in each transcription: the smallest s in .05-.30 whose mean
   full-page T419c S2 z (20 draws) reaches the Voynich's own full-page S2 z; A uses B's s. X's z must reach 2 in >= 80% of draws.
Rule, fixed before running, per layout and transcription: controls must pass, else control-failed. "held across the page" if
z >= 2; "not held" if z < .5; else undecided. Verdict per layout: the same reading in ZL and IT2a, else undecided. B is a new test
on T419c's pages; A is data T419c could not score.
Descriptive: full-page S2 (T419c's statistic, recomputed), same-glyph cross-half z (e, i), within-half e-i z.
Usage: t421c_stroke_halves.py REPO BIBLES WORK DL OUT.md"""
import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402,F401
from t282_sheets import load  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t412b_run_lengths import FILES, runs  # noqa: E402
from t419c_stroke_sessions import key, page_res, permute, strata, z2  # noqa: E402

SEED, NPERM, NCPERM, NCTL, NCAL, MINH, BAR = 4213, 2000, 300, 50, 20, 5, 2.
GRID = (.05, .075, .10, .125, .15, .20, .25, .30)


def half_tokens(L, g):
    by = collections.defaultdict(list)
    for l in L: by[key(l[1])].append(l)
    out = []
    for p, ls in by.items():
        h = len(ls) // 2
        for half, sub in ((0, ls[:h]), (1, ls[h:])):
            out += [(p, t[1], t[2], half) for t in runs(sub, g)]
    return out


def half_res(T):
    fm = collections.defaultdict(list)
    for p, f, l, h in T: fm[f].append(l)
    fm = {f: statistics.mean(v) for f, v in fm.items()}; s = collections.defaultdict(list)
    for p, f, l, h in T: s[(p, h)].append(l - fm[f])
    return {ph: statistics.mean(v) for ph, v in s.items() if len(v) >= MINH}


def corr(a, b):
    try: return statistics.correlation(a, b)
    except statistics.StatisticsError: return 0.


def full(T): return page_res([(p, f, l) for p, f, l, h in T])


def pages4(Re, Ri):
    return sorted(p for p in {p for p, _ in Re} if all(x in R for R in (Re, Ri) for x in ((p, 0), (p, 1))))


def xstat(Re, Ri, ps, sec=None):
    """sec: page -> page whose second half is used (permutation)."""
    sec = sec or {p: p for p in ps}
    r1 = corr([Re[(p, 0)] for p in ps], [Ri[(sec[p], 1)] for p in ps]); r2 = corr([Ri[(p, 0)] for p in ps], [Re[(sec[p], 1)] for p in ps])
    return (r1 + r2) / 2


def same(R, ps, sec=None):
    sec = sec or {p: p for p in ps}
    return corr([R[(p, 0)] for p in ps], [R[(sec[p], 1)] for p in ps])


def within(Re, Ri, ps, sec=None):
    sec = sec or {p: p for p in ps}
    return (corr([Re[(p, 0)] for p in ps], [Ri[(sec[p], 0)] for p in ps]) + corr([Re[(p, 1)] for p in ps], [Ri[(sec[p], 1)] for p in ps])) / 2


def zof(fn, Re, Ri, ps, st, r, n):
    o = fn(Re, Ri, ps); ident = {p: p for p in ps}
    nul = [fn(Re, Ri, ps, permute(ident, st, r)) for _ in range(n)]
    return (o - statistics.mean(nul)) / (statistics.pstdev(nul) or 1e-9), o, len(ps)


def xz(Te, Ti, st, r, n=NPERM):
    Re, Ri = half_res(Te), half_res(Ti); ps = pages4(Re, Ri)
    return zof(xstat, Re, Ri, ps, st, r, n)


def negative(Ti, st, r):
    m = permute({p: p for p in {t[0] for t in Ti}}, st, r)
    return [(m[p], f, l, h) for p, f, l, h in Ti]


def plant(T, unit, s, r):
    return [(p, f, min(4, max(1, l + unit[p])) if p in unit and r.random() < s else l, h) for p, f, l, h in T]


def planted(Te, Ti, st, s, r):
    Tn = negative(Ti, st, r); unit = {p: r.choice((1, -1)) for p in {t[0] for t in Te} | {t[0] for t in Tn}}
    return plant(Te, unit, s, r), plant(Tn, unit, s, r)


if __name__ == "__main__":
    repo, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[5]); r = random.Random(SEED)
    words, info, order, pos = load(repo)
    md = ["## T421c: is the e/i stroke habit held across the page?\n",
          f"X = mean of r(e first half, i second half) and r(i first half, e second half), half residuals over >= {MINH} tokens; null permutes second halves among pages of the same quire, layout, hand and illustration type ({NPERM}x). "
          f"Controls: {NCTL} draws; negative = i pages permuted within stratum; positive = negative plus a shared one-stroke shift on a share s of each page's runs, s calibrated to the Voynich B full-page S2 z.\n"]
    cal_rows, ctl_rows, vrows, res, ok = [], [], [], {}, {}
    for k, f in FILES.items():
        L = lines(repo / f); s_star = None
        for lg in "BA":
            S = [l for l in L if l[0] == lg]; Te, Ti = half_tokens(S, "e"), half_tokens(S, "i")
            st = strata(info, {t[0] for t in Te} | {t[0] for t in Ti})
            fz, _, fo = z2(full(Te), full(Ti), st, r, NPERM)
            if lg == "B":
                for s in GRID:
                    zs = []
                    for _ in range(NCAL):
                        Pe, Pi = planted(Te, Ti, st, s, r); zs.append(z2(full(Pe), full(Pi), st, r, NCPERM)[0])
                    cal_rows.append(f"| {k} | {s:.3f} | {statistics.mean(zs):+.2f} | {fz:+.2f} |")
                    if statistics.mean(zs) >= fz: s_star = s; break
                if s_star is None: s_star = GRID[-1]
            neg, posz = [], []
            for _ in range(NCTL):
                neg.append(xz(Te, negative(Ti, st, r), st, r, NCPERM)[0])
                Pe, Pi = planted(Te, Ti, st, s_star, r); posz.append(xz(Pe, Pi, st, r, NCPERM)[0])
            a, b = sum(x < BAR for x in neg) / NCTL, sum(x >= BAR for x in posz) / NCTL; c = a >= .9 and b >= .8; ok[(k, lg)] = c
            ctl_rows.append(f"| {k} | {lg} | {s_star:.3f} | {a:.2f} ({statistics.mean(neg):+.2f}) | {b:.2f} ({statistics.mean(posz):+.2f}) | {'pass' if c else 'FAIL'} |")
            z, o, n = xz(Te, Ti, st, r); res[(k, lg)] = z
            Re, Ri = half_res(Te), half_res(Ti); ps = pages4(Re, Ri)
            ze = zof(lambda a_, b_, ps_, sec=None: same(a_, ps_, sec), Re, Ri, ps, st, r, NPERM)
            zi = zof(lambda a_, b_, ps_, sec=None: same(b_, ps_, sec), Re, Ri, ps, st, r, NPERM)
            zw = zof(within, Re, Ri, ps, st, r, NPERM)
            vrows.append(f"| {k} | {lg} | {n} | {o:+.3f} | {z:+.2f} | {fo:+.3f} ({fz:+.2f}) | {ze[1]:+.3f} ({ze[0]:+.2f}) | {zi[1]:+.3f} ({zi[0]:+.2f}) | {zw[1]:+.3f} ({zw[0]:+.2f}) |")
            print(k, lg, s_star, a, b, z, file=sys.stderr, flush=True)
    md += ["### Calibration (B): plant share s against the Voynich's full-page S2 z", "", "| Transcription | s | Plant mean full-page z | Voynich full-page z |", "|---|---:|---:|---:|"] + cal_rows
    md += ["", "### Controls", "", "| Transcription | Layout | s | Negative: share z < 2 (mean z) | Positive: share z >= 2 (mean z) | Pass |", "|---|---|---:|---|---|---|"] + ctl_rows
    md += ["", "### Voynich", "", "| Transcription | Layout | Pages | X (cross-half, cross-glyph r) | z | Full-page e-i r (z) | e first-second half r (z) | i first-second half r (z) | Within-half e-i r (z) |",
           "|---|---|---:|---:|---:|---|---|---|---|"] + vrows
    out = []
    for lg in "BA":
        if not (ok[("ZL", lg)] and ok[("IT", lg)]): out.append(f"{lg}: control-failed (ZL {'pass' if ok[('ZL', lg)] else 'fail'}, IT2a {'pass' if ok[('IT', lg)] else 'fail'})"); continue
        rd = {k: "held across the page" if res[(k, lg)] >= BAR else "not held" if res[(k, lg)] < .5 else "undecided" for k in FILES}
        out.append(f"{lg}: " + (rd["ZL"] if rd["ZL"] == rd["IT"] else f"undecided (ZL {rd['ZL']}, IT2a {rd['IT']})"))
    md.append("\nVerdict: " + "; ".join(out) + ".")
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
