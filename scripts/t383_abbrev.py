"""T383d: is an overmark an abbreviation sign? A Latin scribe's stroke above a letter stands for omitted letters (terrā = terram), so
the marked word is used where the longer, unabbreviated word is used. For a mark class: twin types w1 (marked) and w0 (the same word
with that slot unmarked), both >= MINF tokens. Their context similarity (T378: mean cosine of left-neighbour, right-neighbour and page
counts) to the longer words E (attested types that become w0 when one glyph is deleted) and, as the reference, to the same-length
words S (one glyph of w0 substituted). Per twin pair: DiD = mean_E[sim(w1,e) - sim(w0,e)] - mean_S[sim(w1,s) - sim(w0,s)].
An abbreviation makes DiD > 0. z of the mean DiD against flipping each pair's sign. The shorter words D (one glyph of w0 deleted)
are reported the same way.
Controls: Latin Bible poured into the Voynich lines. Positive: a final m after a vowel dropped and the vowel marked (A E I O U) at
rate .7. Negative: vowels marked at random (rate .3), nothing dropped. Voynich positive: for a random half of the unmarked types e
that have a twin pair (w1, w0) with w0 = e minus one glyph, half of e's tokens rewritten as w1.
Usage: t383_abbrev.py REPO BIBLES WORK DL TRANSCRIPTION OUT.md OUT.json [NPERM]"""
import collections, json, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t227_228 import bible_u  # noqa: E402
from t231_naibbe_hybrid import clean  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t356_vertical_word import pour  # noqa: E402
from t378_allographs import cos, vectors  # noqa: E402

MINF, NPERM, ZBAR = 5, 2000, 5.
CLASSES = {"plume": {"sh": "ch"}, "loop-t": {"t": "k"}, "loop-k": {"k": "t"}, "bench": {"ckh": "k", "cth": "t", "cph": "p", "cfh": "f"}}
LATIN = {"vowel": {v.upper(): v for v in "aeiou"}}


def sim(V, a, b): return statistics.mean(cos(V[a][k], V[b][k]) for k in range(3))


def twins(T, unmark):
    """(w1, w0) pairs: w0 = w1 with one marked slot unmarked; both attested."""
    S = set(T); out = []
    for w in T:
        for i, g in enumerate(w):
            if g in unmark:
                w0 = w[:i] + (unmark[g],) + w[i + 1:]
                if w0 in S: out.append((w, w0))
    return out


def analyse(L, unmark):
    V, f = vectors(L); T = [w for w, n in f.items() if n >= MINF]
    dele = collections.defaultdict(set); sub = collections.defaultdict(set)
    for t in T:
        for i in range(len(t)):
            dele[t[:i] + t[i + 1:]].add(t); sub[(t[:i], t[i + 1:])].add(t)
    rows = []
    for w1, w0 in twins(T, unmark):
        E = dele[w0] - {w1}; Sm = set().union(*(sub[(w0[:i], w0[i + 1:])] for i in range(len(w0)))) - {w0, w1}
        Dn = {w0[:i] + w0[i + 1:] for i in range(len(w0))} & set(T)
        if not E or not Sm: continue
        d = lambda X: statistics.mean(sim(V, w1, x) - sim(V, w0, x) for x in X)
        dS = d(Sm); rows.append(dict(w1=w1, w0=w0, did=d(E) - dS, dd=(d(Dn) - dS) if Dn else None, nE=len(E), nS=len(Sm)))
    return rows


def ztest(x, r, nperm):
    if len(x) < 3: return dict(n=len(x), mean=float("nan"), z=float("nan"))
    o = statistics.mean(x); null = []
    for _ in range(nperm): null.append(statistics.mean(v if r.random() < .5 else -v for v in x))
    return dict(n=len(x), mean=o, z=(o - statistics.mean(null)) / (statistics.pstdev(null) or 1e-9))


def summary(rows, r, nperm):
    return dict(did=ztest([x["did"] for x in rows], r, nperm), dd=ztest([x["dd"] for x in rows if x["dd"] is not None], r, nperm))


def plant_latin(B, r, mode):
    out = []
    for lg, pg, ws, gaps, st, en in B:
        nw = []
        for w in ws:
            w = list(w)
            if mode == "abbrev" and len(w) > 2 and w[-1] == "m" and w[-2] in "aeiou" and r.random() < .7: w = w[:-2] + [w[-2].upper()]
            elif mode == "random": w = [g.upper() if g in "aeiou" and r.random() < .3 else g for g in w]
            nw.append(tuple(w))
        out.append((lg, pg, nw, gaps, st, en))
    return out


def plant_voynich(L, unmark, r):
    V, f = vectors(L); T = [w for w, n in f.items() if n >= MINF]; target = {}
    dele = collections.defaultdict(set)
    for t in T:
        for i in range(len(t)): dele[t[:i] + t[i + 1:]].add(t)
    for w1, w0 in twins(T, unmark):
        for e in sorted(dele[w0] - {w1}):
            if e not in target and r.random() < .5: target[e] = w1
    out = []
    for lg, pg, ws, gaps, st, en in L:
        out.append((lg, pg, [target[tuple(w)] if tuple(w) in target and r.random() < .5 else tuple(w) for w in ws], gaps, st, en))
    return out, len(target)


if __name__ == "__main__":
    repo, bib, src, outp, outj = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), sys.argv[5], Path(sys.argv[6]), Path(sys.argv[7])
    nperm = int(sys.argv[8]) if len(sys.argv) > 8 else NPERM; r = random.Random(3834); L = lines(repo / src)
    B = pour(L, [w for w in (clean(x) for x in bible_u(bib, "Latin")) if w])
    R = {}
    R["latin_abbrev"] = summary(analyse(plant_latin(B, r, "abbrev"), LATIN["vowel"]), r, nperm)
    R["latin_random"] = summary(analyse(plant_latin(B, r, "random"), LATIN["vowel"]), r, nperm)
    Lp, nt = plant_voynich(L, CLASSES["plume"], r); R["voynich_planted_plume"] = summary(analyse(Lp, CLASSES["plume"]), r, nperm)
    R["voynich_planted_plume"]["planted_types"] = nt
    ex = {}
    for lang in ("AB", "A", "B"):
        LL = L if lang == "AB" else [l for l in L if l[0] == lang]
        for cls, um in CLASSES.items():
            rows = analyse(LL, um); R[f"voynich_{lang}_{cls}"] = summary(rows, r, nperm)
            if lang == "AB": ex[cls] = sorted(rows, key=lambda x: -x["did"])[:5]
    ok = R["latin_abbrev"]["did"]["z"] >= ZBAR and abs(R["latin_random"]["did"]["z"]) < ZBAR and R["voynich_planted_plume"]["did"]["z"] >= ZBAR
    R["controls_ok"] = ok; outj.write_text(json.dumps(R, indent=1, default=str))
    md = [f"## T383d: overmarks as abbreviation signs ({src})\n",
          f"Twin pairs (marked w1, unmarked w0, both >= {MINF} tokens). DiD = how much closer w1 is than w0 to the longer words (w0 plus one glyph), "
          f"minus the same for same-length words (one glyph of w0 substituted). Shorter: the same for words with one glyph of w0 deleted. "
          f"z against {nperm} sign flips per pair.\n",
          "| Text | Pairs | Mean DiD (longer) | z | Pairs with shorter words | Mean (shorter) | z |", "|---|---:|---:|---:|---:|---:|---:|"]
    for k, v in R.items():
        if not isinstance(v, dict) or "did" not in v: continue
        md.append(f"| {k} | {v['did']['n']} | {v['did']['mean']:+.4f} | {v['did']['z']:.1f} | {v['dd']['n']} | {v['dd']['mean']:+.4f} | {v['dd']['z']:.1f} |")
    md += ["", "Top pairs by DiD (A+B):\n"]
    for cls, rows in ex.items():
        md.append(f"- {cls}: " + "; ".join(f"`{''.join(x['w1'])}`/`{''.join(x['w0'])}` {x['did']:+.3f}" for x in rows))
    md += ["", f"- Controls pass: {ok} (Latin abbreviation z >= {ZBAR:.0f}, Latin random |z| < {ZBAR:.0f}, planted Voynich plume z >= {ZBAR:.0f}).",
           f"- Rule, fixed before the run: a class acts as an abbreviation sign if its A+B mean DiD > 0 with z >= {ZBAR:.0f} in both transcriptions; "
           "refuted if z < 2 in both; undecided otherwise. A and B rows and the shorter-word column are descriptive. Cross-transcription verdict in t383d.md.\n"]
    outp.write_text("\n".join(md)); print("\n".join(md))
