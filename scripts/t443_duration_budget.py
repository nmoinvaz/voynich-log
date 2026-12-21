"""T443: are the words written to a fixed spoken length, with some signs said long and some short?
Scribe's process tested: each sign is said short (one beat) or long (two beats), and the scribe writes words to about the same
number of beats, as a verse or chant unit would be; that would make the written words unusually even in length (Voynich CV of
glyphs per word .35-.37 vs .45-.60 in European languages). Then some short/long split of the signs makes the beat count far more
even than the sign count, more than the same search achieves on natural text or on generators.
Statistic: weights w in {1, 2} per unit (glyph or letter seen in >= 0.1% of word tokens; rarer units weigh 1). W = sum of weights
over a word's units, N = its unit count. R = CV(W) / CV(N) over word tokens. w is fitted on half the pages (greedy bit flips from
300 random starts, minimizing CV(W)) and R is measured on the other half; R is the mean of the two directions. Pages: the
Voynich's own (alternate pages); Bibles and Naibbe in 250-word pseudo-pages; Timm in his own pages.
Controls: natural Bibles (Latin, Italian, German, French, English, Czech, Hungarian, Finnish, Greek, Hebrew, Arabic, Turkish;
first 35,000 words, letters as in T392); generators Naibbe and Timm. Planted budget: Latin words with secret weights in {1, 2}
per letter, each token kept with probability exp(-(W* - T)^2 / (2 s^2)), T = median W*, s = 1 (strong) and 2 (mild), to 35,000.
Rule, fixed before running. Controls pass if the strong plant's R is at least .05 below the lowest natural R. Then the Voynich
(ZL and IT2a each): "supported" if R is at least .05 below the lowest natural R and below both generators; "refuted" if R is above
the lowest natural R minus .02; else "undecided". A verdict needs ZL and IT2a to agree.
Usage: t443_duration_budget.py REPO BIBLES WORK DL OUT.md"""
import collections, math, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t328_gap_junction as T  # noqa: E402
import t351_chunk_solve as C  # noqa: E402
from t227_228 import bible_u  # noqa: E402
from t392_cv_language import norm  # noqa: E402

SEED, NSTART, MINSHARE, NWORDS = 443, 300, .001, 35000
LANGS = ("Latin", "Italian", "German", "French", "English", "Czech", "Hungarian", "Finnish", "Greek", "Hebrew", "Arabic", "Turkish")


def pseudo(words, size=250):
    return [words[i:i + size] for i in range(0, len(words), size)]


def moments(words, units):
    """Mean vector and covariance of per-word unit counts; the last feature counts rare units (weight fixed at 1)."""
    ix = {u: i for i, u in enumerate(units)}; k = len(units) + 1; n = len(words)
    rows = []
    for w in words:
        v = [0] * k
        for g in w: v[ix.get(g, k - 1)] += 1
        rows.append(v)
    mu = [sum(r[i] for r in rows) / n for i in range(k)]
    cov = [[0.0] * k for _ in range(k)]
    for r in rows:
        d = [r[i] - mu[i] for i in range(k)]
        for i in range(k):
            di = d[i]
            if di:
                ci = cov[i]
                for j in range(k): ci[j] += di * d[j]
    return mu, [[c / n for c in row] for row in cov]


def cv2(w, mu, cov):
    k = len(w); m = sum(w[i] * mu[i] for i in range(k)); v = sum(w[i] * sum(cov[i][j] * w[j] for j in range(k)) for i in range(k))
    return v / (m * m)


def fit(mu, cov, rnd):
    k = len(mu); best = (math.inf, None)
    for _ in range(NSTART):
        w = [rnd.choice((1, 2)) for _ in range(k - 1)] + [1]
        sw = [sum(cov[i][j] * w[j] for j in range(k)) for i in range(k)]; v = sum(w[i] * sw[i] for i in range(k)); m = sum(w[i] * mu[i] for i in range(k))
        while True:
            bc, bg = v / (m * m), -1
            for g in range(k - 1):
                d = 1 if w[g] == 1 else -1; nv = v + 2 * d * sw[g] + cov[g][g]; nm = m + d * mu[g]
                if nv / (nm * nm) < bc - 1e-12: bc, bg = nv / (nm * nm), g
            if bg < 0: break
            d = 1 if w[bg] == 1 else -1; v += 2 * d * sw[bg] + cov[bg][bg]; m += d * mu[bg]; w[bg] += d
            for i in range(k): sw[i] += d * cov[i][bg]
        if v / (m * m) < best[0]: best = (v / (m * m), w[:])
    return best[1]


def score(pages, rnd):
    halves = [[w for i, pg in enumerate(pages) if i % 2 == h for w in pg] for h in (0, 1)]
    allw = halves[0] + halves[1]; c = collections.Counter(g for w in allw for g in w); tot = sum(c.values())
    units = sorted(u for u, k in c.items() if k / len(allw) >= MINSHARE)
    M = [moments(h, units) for h in halves]; ones = [1] * (len(units) + 1); rs, ws = [], []
    for a, b in ((0, 1), (1, 0)):
        w = fit(*M[a], rnd); rs.append(math.sqrt(cv2(w, *M[b]) / cv2(ones, *M[b]))); ws.append(w)
    longs = [u for u, x, y in zip(units, ws[0], ws[1]) if x == 2 and y == 2]
    n = [len(w) for w in allw]
    return dict(R=statistics.mean(rs), Rs=rs, cvN=statistics.pstdev(n) / statistics.mean(n), long=longs, units=len(units), words=len(allw))


def planted(bib, s, rnd):
    ws = [w for w in (norm(x) for x in bible_u(bib, "Latin")) if w]; letters = sorted({g for w in ws for g in w})
    sec = {g: rnd.choice((1, 2)) for g in letters}; Ws = [sum(sec[g] for g in w) for w in ws]; t = statistics.median(Ws); out = []
    for w, x in zip(ws, Ws):
        if rnd.random() < math.exp(-((x - t) ** 2) / (2 * s * s)): out.append(w)
        if len(out) == NWORDS: break
    return out


if __name__ == "__main__":
    repo, bib, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[5]); rnd = random.Random(SEED)
    md = ["## T443: words written to a fixed spoken length (signs said short or long)?\n",
          "R = CV(beats per word) / CV(signs per word), best short/long split fitted on half the pages and measured on the other half.\n",
          "### Controls\n", "| Text | Words | Units | CV signs/word | R (two directions) | Signs found long in both halves |", "|---|---:|---:|---:|---|---|"]
    res = {}
    def row(name, pages):
        r = score(pages, rnd); res[name] = r["R"]
        md.append(f"| {name} | {r['words']:,} | {r['units']} | {r['cvN']:.3f} | {r['R']:.3f} ({r['Rs'][0]:.3f}, {r['Rs'][1]:.3f}) | {' '.join(r['long']) or '-'} |")
        print(name, r["R"], file=sys.stderr, flush=True)
    for lang in LANGS: row(lang, pseudo([w for w in (norm(x) for x in bible_u(bib, lang)[:NWORDS]) if w]))
    for k in ("naibbe", "timm"):
        pg = [list(p) for p in C.text_pages(repo, k)]; row(k.capitalize(), pg if k == "timm" else pseudo([w for p in pg for w in p]))
    for s in (1, 2): row(f"Latin, planted budget s = {s}", pseudo(planted(bib, s, random.Random(SEED + s))))
    nmin = min(res[l] for l in LANGS); ok = res["Latin, planted budget s = 1"] <= nmin - .05
    md.append(f"\nLowest natural R {nmin:.3f}; strong plant {res['Latin, planted budget s = 1']:.3f}: controls {'pass' if ok else 'FAIL'} (plant at least .05 below).\n")
    md += ["### Voynich" + ("" if ok else " (NOT SCORED: control failed; exploratory only)") + "\n",
           "| Transcription | Words | Units | CV signs/word | R (two directions) | Signs found long in both halves | Reading |", "|---|---:|---:|---:|---|---|---|"]
    verdict = []
    for name, f in (("ZL", "ZL3b-n.txt"), ("IT2a", "IT2a-n.txt")):
        by = collections.defaultdict(list)
        for l in T.lines(repo / "voynich_20261028/data" / f): by[l[1]] += [tuple(w) for w in l[2]]
        r = score([by[p] for p in by], rnd)
        rd = "supported" if r["R"] <= nmin - .05 and r["R"] < min(res["Naibbe"], res["Timm"]) else "refuted" if r["R"] > nmin - .02 else "undecided"
        verdict.append(rd)
        md.append(f"| {name} | {r['words']:,} | {r['units']} | {r['cvN']:.3f} | {r['R']:.3f} ({r['Rs'][0]:.3f}, {r['Rs'][1]:.3f}) | {' '.join(r['long']) or '-'} | {rd} |")
    md.append(f"\nVerdict: {verdict[0] if ok and verdict[0] == verdict[1] else 'undecided (transcriptions differ)' if ok else 'control-failed'}.\n")
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md)); print("\n".join(md))
