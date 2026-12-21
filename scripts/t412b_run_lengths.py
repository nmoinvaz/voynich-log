"""T412b: is the length of an e-run or i-run spelled with the word, or counted out apart from it?
Scribe's process tested: (spelled) each word has a fixed spelling and the number of e or i strokes is part of it, as Latin and
Italian double letters are; (counted) the scribe writes the word's frame and then a run of strokes whose number he chooses apart
from the frame, as a tally or a pen habit would give (qokedy / qokeedy / qokeeedy as one word with a free count).
Units: word tokens of paragraph text with exactly one maximal run of the glyph g; frame F = the word with the run replaced by one
marker; L = run length (4+ pooled). Frame share R = (I(L;F) - mean I under the null) / H(L); the null shuffles L among tokens
of the same page (page drift and each page's length mix kept, frame link broken), 100 shuffles. R near 1: the frame fixes the
length; near 0: the length is free of the frame. Interval: R +- 1.96 SE, SE = SD of R over 200 random halves of the pages,
each with its own 5-shuffle null (delete-half jackknife; a page bootstrap biases plug-in MI upward, first run kept).
Natural controls: Latin, Italian and German Bible words (t392 norm: letters, accents dropped) poured into the Voynich's ZL lines (t356.pour), every letter
with >= 400 runs of length 2+. Planted free counts: Latin's most doubled letter with each run's length redrawn from that letter's
own length distribution in 100% (free) and 50% (half) of runs. Descriptive: Timm's generator and the Naibbe cipher in 300-word
pseudo-pages.
Rule, fixed before running. Controls pass if R(free) <= .05, every natural cell has R >= .5, and R(free) < R(half) < the lowest
natural R. Then, per glyph (e, i), layout and transcription: "spelled" if R >= the lowest natural R; "counted" if R <= R(half);
else "partly free". Verdict per glyph and layout: the same answer in ZL and IT2a, else undecided.
Exploratory (not in the rule): given the frame, does L depend on the line's last word, the next word's first glyph, the previous
word's last glyph or the page? Excess conditional MI over shuffles of L within the frame, z.
Usage: t412b_run_lengths.py REPO BIBLES WORK DL OUT.md"""
import collections, math, random, re, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402,F401
from t227_228 import bible_u  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t356_vertical_word import pour  # noqa: E402
from t392_cv_language import norm  # noqa: E402

FILES = {"ZL": "voynich_20261028/data/ZL3b-n.txt", "IT": "voynich_20261028/data/IT2a-n.txt"}
G = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
NNULL, NBOOT, SEED, MINRUN = 100, 200, 4122, 400


def H(c):
    n = sum(c.values()); return -sum(v / n * math.log2(v / n) for v in c.values() if v)


def mi(xs, ys):
    n = len(xs); cx, cy, cxy = collections.Counter(xs), collections.Counter(ys), collections.Counter(zip(xs, ys))
    return sum(c / n * math.log2(c * n / (cx[x] * cy[y])) for (x, y), c in cxy.items())


def cmi(L, X, F):
    """I(L; X | F)."""
    by = collections.defaultdict(list)
    for l, x, f in zip(L, X, F): by[f].append((l, x))
    n = len(L); return sum(len(v) / n * mi([a for a, _ in v], [b for _, b in v]) for v in by.values() if len(v) > 1)


def runs(L, g):
    """Tokens (page, frame, length, line-final, next first, previous last) for words with exactly one run of g."""
    out = []
    for lg, pg, ws, gaps, st, en in L:
        for k, w in enumerate(ws):
            w = tuple(w); idx = [i for i, x in enumerate(w) if x == g]
            if not idx: continue
            seg = [[idx[0]]]
            for i in idx[1:]:
                if i == seg[-1][-1] + 1: seg[-1].append(i)
                else: seg.append([i])
            if len(seg) != 1: continue
            a, b = seg[0][0], seg[0][-1]
            out.append((pg, w[:a] + ("#",) + w[b + 1:], min(4, b - a + 1), k == len(ws) - 1,
                        ws[k + 1][0] if k + 1 < len(ws) else "|", ws[k - 1][-1] if k else "|"))
    return out


def share(T, rnd, boot=True):
    """Frame share R with page-bootstrap interval."""
    pages = collections.defaultdict(list)
    for t in T: pages[t[0]].append(t)
    def stat(T):
        Ls = [t[2] for t in T]; Fs = [t[1] for t in T]; h = H(collections.Counter(Ls))
        return mi(Ls, Fs), h
    def null(T, k):
        by = collections.defaultdict(list)
        for i, t in enumerate(T): by[t[0]].append(i)
        Ls = [t[2] for t in T]; Fs = [t[1] for t in T]; out = []
        for _ in range(k):
            nl = Ls[:]
            for idx in by.values():
                v = [Ls[i] for i in idx]; rnd.shuffle(v)
                for i, x in zip(idx, v): nl[i] = x
            out.append(mi(nl, Fs))
        return statistics.mean(out)
    o, h = stat(T); nm = null(T, NNULL); R = (o - nm) / h if h else float("nan")
    if not boot: return R, None, None
    keys = list(pages); bs = []
    for _ in range(NBOOT):
        S = [t for p in rnd.sample(keys, len(keys) // 2) for t in pages[p]]
        ob, hb = stat(S); bs.append((ob - null(S, 5)) / hb if hb else 0)
    se = statistics.pstdev(bs); return R, R - 1.96 * se, R + 1.96 * se


def anatomy(T, rnd):
    """Exploratory: excess I(L; X | frame) for X in line-final, next first glyph, previous last glyph, page; null shuffles L within frame."""
    Ls = [t[2] for t in T]; Fs = [t[1] for t in T]; by = collections.defaultdict(list)
    for i, f in enumerate(Fs): by[f].append(i)
    out = {}
    for name, j in (("line-final", 3), ("next first", 4), ("prev last", 5), ("page", 0)):
        X = [t[j] for t in T]; o = cmi(Ls, X, Fs); nul = []
        for _ in range(40):
            nl = Ls[:]
            for idx in by.values():
                v = [Ls[i] for i in idx]; rnd.shuffle(v)
                for i, x in zip(idx, v): nl[i] = x
            nul.append(cmi(nl, X, Fs))
        out[name] = (o - statistics.mean(nul), (o - statistics.mean(nul)) / (statistics.pstdev(nul) or 1e-9))
    return out


def lengths(T):
    c = collections.Counter(t[2] for t in T); n = sum(c.values()); return " / ".join(f"{c[k] / n:.2f}" for k in (1, 2, 3, 4))


def redraw(L, g, rate, rnd):
    """Copy of poured lines with each run of g given a length drawn from g's run-length distribution, in a share `rate` of runs."""
    dist = [t[2] for t in runs(L, g)]; out = []
    for lg, pg, ws, gaps, st, en in L:
        nw = []
        for w in ws:
            s = "".join(w)
            s = re.sub(f"{g}+", lambda m: g * rnd.choice(dist) if rnd.random() < rate else m[0], s)
            nw.append(tuple(s))
        out.append((lg, pg, nw, gaps, st, en))
    return out


def agreement(Z, I, g):
    """Descriptive: aligned ZL/IT2a words (same page, line and word count) with the same frame; share whose run lengths differ."""
    bz, bi = collections.defaultdict(list), collections.defaultdict(list)
    for l in Z: bz[l[1]].append(l)
    for l in I: bi[l[1]].append(l)
    same = diff = 0
    for pg, la in bz.items():
        if len(la) != len(bi.get(pg, [])): continue
        for a, b in zip(la, bi[pg]):
            if len(a[2]) != len(b[2]): continue
            for wa, wb in zip(a[2], b[2]):
                ta, tb = runs([("", pg, [wa], [False], 0, 0)], g), runs([("", pg, [wb], [False], 0, 0)], g)
                if ta and tb and ta[0][1] == tb[0][1]: same += ta[0][2] == tb[0][2]; diff += ta[0][2] != tb[0][2]
    return same + diff, diff / max(same + diff, 1)


def pseudo(words):
    return [("B", f"p{i // 300}", [w], [False], False, False) for i, w in enumerate(words)]


if __name__ == "__main__":
    repo, bib, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[5]); rnd = random.Random(SEED)
    LZ = lines(repo / FILES["ZL"])
    md = ["## T412b: run lengths of e and i, spelled or counted?\n",
          f"Frame share R = excess I(length; frame) / H(length), null = length shuffled within page ({NNULL}x); 95% interval from half-page subsamples.\n",
          "### Controls (Bible words poured into the Voynich's ZL lines)\n", "| Text | Letter | Runs | Lengths 1/2/3/4+ | R (95%) |", "|---|---|---:|---|---|"]
    nat = {}
    for lang in ("Latin", "Italian", "German"):
        P = pour(LZ, [w for w in (norm(x) for x in bible_u(bib, lang)) if w])
        cnt = collections.Counter();
        for l in P:
            for w in l[2]:
                for m in re.finditer(r"(.)\1+", "".join(w)): cnt[m[1]] += 1
        for g, k in cnt.most_common():
            if k < MINRUN: break
            T = runs(P, g); R, lo, hi = share(T, rnd); nat[(lang, g)] = R
            md.append(f"| {lang} | {g} | {len(T)} | {lengths(T)} | {R:.3f} ({lo:.3f} to {hi:.3f}) |")
        if lang == "Latin": LAT, LG = P, cnt.most_common(1)[0][0]
        print(lang, file=sys.stderr, flush=True)
    Rf = share(runs(redraw(LAT, LG, 1.0, random.Random(SEED)), LG), rnd)[0]; Rh = share(runs(redraw(LAT, LG, .5, random.Random(SEED)), LG), rnd)[0]
    nmin = min(nat.values()); ok = Rf <= .05 and nmin >= .5 and Rf < Rh < nmin
    md += [f"| Latin, {LG} lengths redrawn in all runs (free) | {LG} | | | {Rf:.3f} |", f"| Latin, {LG} lengths redrawn in half the runs | {LG} | | | {Rh:.3f} |",
           f"\nLowest natural R {nmin:.3f}; controls {'pass' if ok else 'FAIL'} (free <= .05, natural >= .5, free < half < natural).\n"]
    timm = [tuple(G.findall(w)) for l in open(repo / "voynich_phase6/data/timm_generated_text.txt") if not l.startswith("#") for w in l.split() if w.isalpha()]
    naib = [tuple(G.findall(w)) for w in (repo / "voynich_20261028/controls/generated/naibbe_ciphertext.txt").read_text().split() if w.isalpha()]
    md += ["### Voynich" + ("" if ok else " (NOT SCORED: control failed; exploratory only)"), "",
           "| Text | Glyph | Runs | Lengths 1/2/3/4+ | R (95%) | Reading |", "|---|---|---:|---|---|---|"]
    res, anat = {}, []
    for k, f in FILES.items():
        L = LZ if k == "ZL" else lines(repo / f)
        for lg in "AB":
            S = [l for l in L if l[0] == lg]
            for g in "ei":
                T = runs(S, g); R, lo, hi = share(T, rnd)
                rd = "spelled" if R >= nmin else "counted" if R <= Rh else "partly free"; res[(k, lg, g)] = rd
                md.append(f"| {k} {lg} | {g} | {len(T)} | {lengths(T)} | {R:.3f} ({lo:.3f} to {hi:.3f}) | {rd} |")
                a = anatomy(T, rnd); anat.append(f"| {k} {lg} | {g} | " + " | ".join(f"{a[x][0]:+.4f} ({a[x][1]:.1f})" for x in ("line-final", "next first", "prev last", "page")) + " |")
            print(k, lg, file=sys.stderr, flush=True)
    for name, W in (("Timm generator", timm), ("Naibbe cipher", naib)):
        for g in "ei":
            T = runs(pseudo(W), g)
            if len(T) < 200: continue
            R, lo, hi = share(T, rnd); md.append(f"| {name} | {g} | {len(T)} | {lengths(T)} | {R:.3f} ({lo:.3f} to {hi:.3f}) | descriptive |")
    out = []
    for g in "ei":
        for lg in "AB":
            a, b = res[("ZL", lg, g)], res[("IT", lg, g)]; out.append(f"{g} {lg}: {a if a == b else 'undecided'}")
    LI = lines(repo / FILES["IT"])
    md += ["", "Transcription check (descriptive): aligned ZL / IT2a words with the same frame whose run lengths differ: " +
           ", ".join(f"{g} {d:.3f} of {n}" for g in "ei" for n, d in [agreement(LZ, LI, g)]) + "."]
    md += ["", "### Exploratory: what else sets the length, given the frame (excess bits, z)", "",
           "| Text | Glyph | Line's last word | Next word's first glyph | Previous word's last glyph | Page |", "|---|---|---|---|---|---|"] + anat
    md.append(f"\nVerdict: {'control-failed' if not ok else '; '.join(out)}.")
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
