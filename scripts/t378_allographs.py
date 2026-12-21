"""T378: allograph detector. A scribe's free variants of one letter (two shapes used at will) make word pairs that differ in that glyph
only and are used in the same places: same neighbours, same pages. For every glyph pair (a, b): word types (>= MINF tokens) that
differ only by a <-> b at one position, their context similarity (mean cosine of left-neighbour, right-neighbour and page counts,
neighbours within the line), as a residual against all one-glyph minimal pairs of similar frequency; z of the pair's mean residual.
Positional variants (T375's m/r) sit in different places and are not what this finds.
Control: Latin poured into the Voynich lines, plain and with u written V at random (rate .5), a planted free variant.
Usage: t378_allographs.py REPO BIBLES WORK DL TRANSCRIPTION OUT.md"""
import collections, math, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t227_228 import bible_u  # noqa: E402
from t231_naibbe_hybrid import clean  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t356_vertical_word import pour  # noqa: E402

MINF, MINN, ZBAR, SHARE = 5, 10, 5., .5


def vectors(L):
    V = collections.defaultdict(lambda: (collections.Counter(), collections.Counter(), collections.Counter())); f = collections.Counter()
    for lg, pg, ws, gaps, st, en in L:
        ws = [tuple(w) for w in ws]
        for j, w in enumerate(ws):
            f[w] += 1; l, rr, p = V[w]; p[pg] += 1
            if j > 0 and not gaps[j]: l[ws[j - 1]] += 1
            if j < len(ws) - 1 and not gaps[j + 1]: rr[ws[j + 1]] += 1
    return V, f


def cos(a, b):
    if not a or not b: return 0.
    s = sum(v * b[k] for k, v in a.items() if k in b)
    return s / (math.sqrt(sum(v * v for v in a.values())) * math.sqrt(sum(v * v for v in b.values())))


def scores(L):
    V, f = vectors(L); T = [w for w, n in f.items() if n >= MINF]; grp = collections.defaultdict(list)
    for w in T:
        for i in range(len(w)): grp[(w[:i], w[i + 1:])].append((w[i], w))
    pairs = []
    for (pre, _), mem in grp.items():
        for x in range(len(mem)):
            for y in range(x + 1, len(mem)):
                (a, u), (b, v) = mem[x], mem[y]
                sim = statistics.mean(cos(V[u][k], V[v][k]) for k in range(3)); fb = tuple(sorted((round(math.log2(f[u])), round(math.log2(f[v])))))
                pos = "first" if not pre else "last" if len(pre) == len(u) - 1 else "inside"
                pairs.append((tuple(sorted((a, b))), sim, fb, pos))
    base = collections.defaultdict(list)
    for _, s, fb, _ in pairs: base[fb].append(s)
    bm = {k: statistics.mean(v) for k, v in base.items()}; res = [(k, s - bm[fb], pos) for k, s, fb, pos in pairs]
    sd = statistics.pstdev([x for _, x, _ in res]) or 1e-9; by = collections.defaultdict(list); bypos = collections.defaultdict(lambda: collections.Counter())
    for k, x, pos in res: by[k].append(x); bypos[k][pos] += 1
    out = [(k, len(v), statistics.mean(v), statistics.mean(v) / (sd / math.sqrt(len(v))), bypos[k]) for k, v in by.items() if len(v) >= MINN]
    return sorted(out, key=lambda t: -t[3]), len(pairs)


if __name__ == "__main__":
    repo, bib, src, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), sys.argv[5], Path(sys.argv[6]); r = random.Random(378)
    L = lines(repo / src); B = pour(L, [w for w in (clean(x) for x in bible_u(bib, "Latin")) if w])
    P = [(lg, pg, [tuple("V" if y == "u" and r.random() < .5 else y for y in w) for w in ws], gaps, st, en) for lg, pg, ws, gaps, st, en in B]
    rows = [("Latin in the Voynich's lines", scores(B)), ("Latin, u written V at random", scores(P)), ("Voynich A+B", scores(L)),
            ("Voynich A", scores([l for l in L if l[0] == "A"])), ("Voynich B", scores([l for l in L if l[0] == "B"]))]
    planted = next((t for t in rows[1][1][0] if t[0] == ("V", "u")), None)
    ctl = planted is not None and rows[1][1][0][0][0] == ("V", "u") and planted[3] >= ZBAR
    bar = SHARE * planted[2] if planted else float("inf")
    md = [f"## T378: allograph detector ({src})\n", f"Minimal pairs of word types (>= {MINF} tokens) differing in one glyph; context similarity residual against "
          f"all minimal pairs of similar frequency; glyph pairs with >= {MINN} minimal pairs.\n",
          "| Text | Minimal pairs | Top glyph pairs: residual (pairs, z; positions first/inside/last) |", "|---|---:|---|"]
    for name, (sc, npairs) in rows:
        md.append(f"| {name} | {npairs} | " + "; ".join(f"`{a}`/`{b}` {m:+.3f} ({n}, {z:.1f}; {p['first']}/{p['inside']}/{p['last']})" for (a, b), n, m, z, p in sc[:8]) + " |")
    zbar = max(ZBAR, rows[0][1][0][0][3] + 2); v = rows[2][1][0]; cand = [t for t in v if t[3] >= zbar and t[2] >= bar]
    verdict = ("control-failed: the planted u/V is not the top pair at z >= 5" if not ctl else
               f"supported: free-variant candidates {', '.join(f'{a}/{b}' for (a, b), *_ in cand)}" if cand else "refuted: no glyph pair behaves like the planted free variant")
    md += ["", f"- Rule, fixed before the run: the planted u/V must be the top Latin pair with z >= {ZBAR}. A Voynich A+B glyph pair is a free-variant "
           f"candidate if z >= {zbar:.1f} (the larger of {ZBAR} and plain Latin's top pair + 2) and its mean residual is >= {SHARE} of the planted pair's ({bar:+.3f}). Positions, A and B rows are descriptive. "
           "High similarity can also mean inflections of one word; a candidate is not yet a merge.", f"- Verdict: {verdict}\n"]
    outp.write_text("\n".join(md)); print("\n".join(md))
