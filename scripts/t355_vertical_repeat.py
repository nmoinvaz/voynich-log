"""T355: do words in unsplit lines repeat the first glyph (or the whole word) of the word straight above them? Pairs: consecutive no-gap
lines of one paragraph; each non-first lower word against the upper word d words from the one covering its start offset (d = 0, +-1, +-2).
The null permutes the lower glyph within (page, fifth of the line where the lower word starts), so position-in-line habits cancel.
Usage: t355_vertical_repeat.py REPO BIBLES WORK DL TRANSCRIPTION OUT.md"""
import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t328_gap_junction import lines  # noqa: E402
from t348_vertical_avoid import cover, offsets  # noqa: E402

NPERM, SEED, DS = 1000, 355, (-2, -1, 0, 1, 2)


def pairs(L):
    out = collections.defaultdict(list)
    for i in range(1, len(L)):
        a, b = L[i - 1], L[i]
        if a[1] != b[1] or b[4] or a[5] or any(a[3]) or any(b[3]): continue
        oa, _ = offsets(a[2]); ob, nb = offsets(b[2])
        for k in range(1, len(b[2])):
            c = cover(a[2], oa, ob[k]); st = (b[1], min(4, 5 * ob[k] // max(nb, 1)))
            for d in DS:
                if 0 <= c + d < len(a[2]): out[d].append((st, a[2][c + d], b[2][k]))
    return out


def oe(P, r, f):
    A = [f(p[1]) for p in P]; B = [f(p[2]) for p in P]; st = collections.defaultdict(list)
    for i, p in enumerate(P): st[p[0]].append(i)
    o, ns = sum(x == y for x, y in zip(A, B)), []
    for _ in range(NPERM):
        nb = B[:]
        for idx in st.values():
            v = [B[i] for i in idx]; r.shuffle(v)
            for i, x in zip(idx, v): nb[i] = x
        ns.append(sum(x == y for x, y in zip(A, nb)))
    m = statistics.mean(ns); return len(P), o / max(m, 1e-9), (o - m) / (statistics.pstdev(ns) or 1e-9)


if __name__ == "__main__":
    repo, src, outp = Path(sys.argv[1]).resolve(), sys.argv[5], Path(sys.argv[6]); r = random.Random(SEED)
    L = lines(repo / src); pages = sorted({l[1] for l in L}); r.shuffle(pages); half = {p: i % 2 for i, p in enumerate(pages)}
    P = pairs(L); first, word = (lambda w: w[0]), (lambda w: tuple(w)); res = {}
    for d in DS:
        for h in (0, 1): res[(d, h)] = oe([p for p in P[d] if half[p[0][0]] == h], r, first)
        res[(d, "all")] = oe(P[d], r, first); res[(d, "word")] = oe(P[d], r, word)
    sup = all(res[(0, h)][1] >= 1.05 and res[(0, h)][2] >= 3 and res[(0, h)][1] > max(res[(-2, h)][1], res[(2, h)][1]) for h in (0, 1))
    ref = all(res[(0, h)][2] < 2 for h in (0, 1))
    verdict = ("supported: words repeat the first glyph of the word straight above, beyond position-in-line habits" if sup else
               "refuted: the excess goes away once position in the line is held" if ref else "undecided")
    md = [f"## T355: first glyph of the word straight above ({src})\n",
          f"No-gap consecutive lines of one paragraph; each non-first lower word against the upper word d words from the one above its start. "
          f"Null: lower word permuted within (page, fifth of the line), {NPERM} permutations. Pages split at random into halves (seed {SEED}).\n",
          "| d (words from straight above) | n | Same first glyph O/E | z | Half 1: O/E, z | Half 2: O/E, z | Same whole word O/E | z |",
          "|---:|---:|---:|---:|---|---|---:|---:|"]
    for d in DS:
        n, o, z = res[(d, "all")]; a, b = res[(d, 0)], res[(d, 1)]; _, ow, zw = res[(d, "word")]
        md.append(f"| {d:+d} | {n} | {o:.2f} | {z:.1f} | {a[1]:.2f}, {a[2]:.1f} | {b[1]:.2f}, {b[2]:.1f} | {ow:.2f} | {zw:.1f} |")
    md += ["", "- Rule, fixed before the run: supported if d = 0 gives O/E >= 1.05, z >= 3 and a higher O/E than d = +-2, in both halves; "
           "refuted if d = 0 gives z < 2 in both halves; else undecided.", f"- Verdict: {verdict}\n"]
    outp.write_text("\n".join(md)); print("\n".join(md))
