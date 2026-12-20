"""T357: rerun the line-to-line tests (T343, T348, T355, T356) with a null free of self-matches. In those tests the null permuted only the
lower word of each pair, but a line is the lower line of one pair and the upper line of the next, so a permuted word could land under itself
and match by construction. Here each pair gets a class from its lower line (parity; for two lines up, every other pair of lines), chosen
so that within a class no line is both upper and lower, and the null permutes within (stratum, class). Counts are summed over classes.
Usage: t357_null_audit.py REPO BIBLES WORK DL TRANSCRIPTION OUT.md"""
import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t227_228 import bible_u  # noqa: E402
from t231_naibbe_hybrid import clean  # noqa: E402
from t328_gap_junction import lines, mi  # noqa: E402
from t348_vertical_avoid import cover, offsets  # noqa: E402
from t356_vertical_word import pour  # noqa: E402

NPERM = 1000


def ok(l): return not any(l[3])


def same_para(L, i, j): return all(L[k][1] == L[j][1] for k in range(i, j + 1)) and not any(L[k][4] for k in range(i + 1, j + 1)) and not any(L[k][5] for k in range(i, j))


def word_pairs(up, lo, cls, d=0, fifth=True):
    oa, na = offsets(up[2]); ob, nb = offsets(lo[2]); out = []
    for k in range(1, len(lo[2])):
        c = cover(up[2], oa, ob[k]) + d
        if 0 <= c < len(up[2]): out.append(((lo[1], min(4, 5 * ob[k] // max(nb, 1)) if fifth else 0, cls), up[2][c], lo[2][k]))
    return out


def collect(L, r):
    out = collections.defaultdict(list); bypage = collections.defaultdict(list)
    for i, l in enumerate(L):
        if ok(l): bypage[l[1]].append(i)
    for i in range(1, len(L)):
        a, b = L[i - 1], L[i]; cls = i % 2
        if not same_para(L, i - 1, i): continue
        out["margin"].append(((b[1], 0, cls), a[2][0], b[2][0]))
        ga = next((k for k, g in enumerate(a[3]) if g), None); gb = next((k for k, g in enumerate(b[3]) if g), None)
        if ga is not None and gb is not None: out["postgap"].append(((b[1], 0, cls), a[2][ga], b[2][gb]))
        if not (ok(a) and ok(b)): continue
        oa, na = offsets(a[2]); ob, _ = offsets(b[2])
        for k in range(1, len(b[2])):
            out["above_page"].append(((b[1], 0, cls), a[2][cover(a[2], oa, ob[k])], b[2][k]))
            if k < len(a[2]): out["same_idx"].append(((b[1], 0, cls), a[2][k], b[2][k]))
            out["shifted"].append(((b[1], 0, cls), a[2][cover(a[2], oa, (ob[k] + na // 2) % (na + 1))], b[2][k]))
        for d in (-2, -1, 0, 1, 2): out[f"d{d}"] += word_pairs(a, b, cls, d)
        if i >= 2 and same_para(L, i - 2, i) and ok(L[i - 2]): out["two_up"] += word_pairs(L[i - 2], b, (i // 2) % 2)
        far = [j for j in bypage[b[1]] if abs(j - i) > 2 and j % 2 != i % 2]
        if far: out["other"] += word_pairs(L[r.choice(far)], b, cls)
    return out


def oe(P, r, f, use_mi=False):
    A = [f(p[1]) for p in P]; B = [f(p[2]) for p in P]; st = collections.defaultdict(list)
    for i, p in enumerate(P): st[p[0]].append(i)
    o, ns, mo, ms = sum(x == y for x, y in zip(A, B)), [], mi(A, B) if use_mi else 0, []
    for _ in range(NPERM):
        nb = B[:]
        for idx in st.values():
            v = [B[i] for i in idx]; r.shuffle(v)
            for i, x in zip(idx, v): nb[i] = x
        ns.append(sum(x == y for x, y in zip(A, nb)))
        if use_mi: ms.append(mi(A, nb))
    m = statistics.mean(ns); z = (o - m) / (statistics.pstdev(ns) or 1e-9)
    mz = (mo - statistics.mean(ms)) / (statistics.pstdev(ms) or 1e-9) if use_mi else None
    return len(P), o / max(m, 1e-9), z, mz


def halves(L, seed):
    pages = sorted({l[1] for l in L}); random.Random(seed).shuffle(pages); return {p: i % 2 for i, p in enumerate(pages)}


if __name__ == "__main__":
    repo, bib, src, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), sys.argv[5], Path(sys.argv[6]); r = random.Random(357)
    L = lines(repo / src); P = collect(L, r)
    for lang in ("Latin", "German"):
        ws = [w for w in (clean(x) for x in bible_u(bib, lang)) if w]; P[lang.lower()] = collect(pour(L, ws), r)["d0"]
    first, word = (lambda w: w[0]), (lambda w: tuple(w)); res = {}

    def run(kind, f, seed, use_mi=False):
        h = halves(L, seed)
        res[(kind, "all")] = oe(P[kind], r, f, use_mi)
        for x in (0, 1): res[(kind, x)] = oe([p for p in P[kind] if h[p[0][0]] == x], r, f)

    for k in ("margin", "postgap"): run(k, first, 348, True)
    for k in ("above_page", "same_idx", "shifted"): run(k, first, 348)
    for d in (-2, -1, 0, 1, 2): run(f"d{d}", first, 355)
    h356 = halves(L, 356)
    for k in ("d0", "d1", "two_up", "other", "latin", "german"):
        res[(k, "w", "all")] = oe(P[k], r, word)
        for x in (0, 1): res[(k, "w", x)] = oe([p for p in P[k] if h356[p[0][0]] == x], r, word)
    g = lambda k, x: res[(k, x)]
    ctl = all(g("margin", x)[1] <= .5 and g("margin", x)[2] <= -5 for x in (0, 1))
    gen = all(g("above_page", x)[1] <= .85 and g("above_page", x)[2] <= -3 for x in (0, 1))
    blk = all((g("above_page", x)[1] >= .95 or g("above_page", x)[2] > -2) and g("postgap", x)[1] <= .8 and g("postgap", x)[2] <= -2 for x in (0, 1))
    v348 = "control-failed" if not ctl else "general" if gen else "block-specific" if blk else "undecided"
    sup = all(g("d0", x)[1] >= 1.05 and g("d0", x)[2] >= 3 and g("d0", x)[1] > max(g("d-2", x)[1], g("d2", x)[1]) for x in (0, 1))
    v355 = "supported" if sup else "refuted" if all(g("d0", x)[2] < 2 for x in (0, 1)) else "undecided"
    w = lambda k, x: res[(k, "w", x)]
    s356 = all(w("d0", x)[1] <= .75 and w("d0", x)[2] <= -4 for x in (0, 1)) and all(w(k, "all")[1] >= .85 for k in ("two_up", "other", "latin", "german"))
    v356 = "supported" if s356 else "refuted" if any(w(k, "all")[1] <= .75 for k in ("other", "latin", "german")) else "undecided"
    row = lambda nm, t, a, b: f"| {nm} | {t[0]} | {t[1]:.2f} | {t[2]:.1f} | {a[1]:.2f}, {a[2]:.1f} | {b[1]:.2f}, {b[2]:.1f} |"
    md = [f"## T357: line-to-line tests rerun without self-matches ({src})\n",
          f"Null permutes the lower word within (stratum, class); within a class no line is both upper and lower, so no word can be compared with "
          f"itself. {NPERM} permutations. Halves as in each original test (seeds 348, 355, 356).\n",
          "### First glyph (T343, T348, T355)\n", "| Pairs | n | O/E | z | Half 1: O/E, z | Half 2: O/E, z |", "|---|---:|---:|---:|---|---|"]
    names = dict(margin="Line openings", postgap="Post-gap openings", above_page="Word straight above (page null)", same_idx="Same word index",
                 shifted="Half a line to the right", **{f"d{d}": f"d = {d:+d} (page and fifth-of-line null)" for d in (-2, -1, 0, 1, 2)})
    for k, nm in names.items(): md.append(row(nm, g(k, "all"), g(k, 0), g(k, 1)))
    md += ["", f"- First-glyph link (MI z), T343: line openings {g('margin', 'all')[3]:.2f}, post-gap openings {g('postgap', 'all')[3]:.2f}.",
           "\n### Same whole word (T356)\n", "| Pairs | n | O/E | z | Half 1: O/E, z | Half 2: O/E, z |", "|---|---:|---:|---:|---|---|"]
    wn = dict(d0="Line above", d1="Line above, one word right", two_up="Two lines above", other="Other line of the page, not adjacent",
              latin="Latin Bible in the Voynich's lines", german="German Bible in the Voynich's lines")
    for k, nm in wn.items(): md.append(row(nm, w(k, "all"), w(k, 0), w(k, 1)))
    md += ["", "- Rule, fixed before the run: each earlier verdict stands if its own rule, applied to these numbers, gives the same verdict; "
           "otherwise it is corrected by a new finding.", f"- T348 rule: {v348}. T355 rule: {v355}. T356 rule: {v356}.\n"]
    outp.write_text("\n".join(md)); print("\n".join(md))
