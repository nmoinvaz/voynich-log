"""T418e: do closing units stack in columns, beyond the whole-word and first-glyph echo?
Scribe's process: item 6 found a word's first glyph repeats the first glyph of the word straight above (O/E 1.10), and T371 put most
of it in whole words repeated from the line above. A scribe whose eye catches the word above as the pen finishes a word would also
repeat its closing unit (last glyph) on its own; a scribe who copies whole words from the line above (or from an exemplar with the same
line breaks) repeats closings only inside repeated words.
Falsifier: among vertically aligned pairs with different words and different first glyphs, the last glyph of the lower word matches
the last glyph of the word above no more than chance.
Pairs: adjacent lines of one paragraph, both without drawing gaps. For each lower word that is neither first nor last in its line, the
upper word is the one covering the lower word's last glyph (glyph-unit offsets, as t348's cover); pairs whose upper word is first or
last in its line are left out (line-edge forms). Kept: different word and different first glyph. Measure: same last glyph; also, as a
second measure, same length in glyph units. Null as T357 (no word may land under itself): lower words permuted within (page, fifth of
the line, parity class of the lower line), 1000 permutations; the filter is applied to each permuted pairing; O/E = observed rate over
the mean null rate, z from the null. References: two lines above, and a non-adjacent line of the same page (other parity).
Controls: Latin and German Bibles poured into the Voynich's lines (negative: O/E < 1.05 or z < 3); Latin poured with 2% of the lower
words replaced by a Latin word ending in the same letter as the word above (positive: z >= 3).
Rule, fixed before running, per layout (A, B), on the last glyph: supported (closings stack on their own) if in ZL and IT2a O/E >= 1.05,
z >= 3 and O/E above both references; refuted if z < 2 in both; else undecided. Control-failed if a control fails. Length descriptive.
Usage: t418e_vertical_close.py REPO BIBLES WORK DL OUT.md"""
import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t227_228 import bible_u  # noqa: E402
from t231_naibbe_hybrid import clean  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t348_vertical_avoid import cover, offsets  # noqa: E402
from t356_vertical_word import pour  # noqa: E402
from t357_null_audit import ok, same_para  # noqa: E402

NPERM, SEED, PLANT = 1000, 4185, .02


def end_pairs(up, lo, cls):
    oa, _ = offsets(up[2]); ob, nb = offsets(lo[2]); out = []
    for k in range(1, len(lo[2]) - 1):
        at = ob[k] + len(lo[2][k]) - 1; c = cover(up[2], oa, at)
        if 0 < c < len(up[2]) - 1: out.append(((lo[1], min(4, 5 * at // max(nb, 1)), cls), tuple(up[2][c]), tuple(lo[2][k]), (lo, k)))
    return out


def collect(L, r):
    out = collections.defaultdict(list); bypage = collections.defaultdict(list)
    for i, l in enumerate(L):
        if ok(l): bypage[l[1]].append(i)
    for i in range(1, len(L)):
        a, b = L[i - 1], L[i]
        if not (same_para(L, i - 1, i) and ok(a) and ok(b)): continue
        out["above"] += end_pairs(a, b, i % 2)
        if i >= 2 and same_para(L, i - 2, i) and ok(L[i - 2]): out["two_up"] += end_pairs(L[i - 2], b, (i // 2) % 2)
        far = [j for j in bypage[b[1]] if abs(j - i) > 2 and j % 2 != i % 2]
        if far: out["other"] += end_pairs(L[r.choice(far)], b, i % 2)
    return out


def oe(P, r, f):
    """Same f(upper) == f(lower) among pairs with different words and first glyphs; lower words permuted within stratum."""
    U = [p[1] for p in P]; W = [p[2] for p in P]; st = collections.defaultdict(list)
    for i, p in enumerate(P): st[p[0]].append(i)
    def rate(Wx):
        keep = [(u, w) for u, w in zip(U, Wx) if u != w and u[0] != w[0]]; return sum(f(u) == f(w) for u, w in keep) / len(keep), len(keep)
    o, n = rate(W); ns = []
    for _ in range(NPERM):
        nw = W[:]
        for idx in st.values():
            v = [W[i] for i in idx]; r.shuffle(v)
            for i, x in zip(idx, v): nw[i] = x
        ns.append(rate(nw)[0])
    m = statistics.mean(ns); return n, o / m, (o - m) / (statistics.pstdev(ns) or 1e-9)


def plant(P, latw, r):
    by = collections.defaultdict(list)
    for w in latw: by[w[-1]].append(w)
    return [(s, u, r.choice(by[u[-1]]) if r.random() < PLANT and by[u[-1]] else w, x) for s, u, w, x in P]


if __name__ == "__main__":
    repo, bib, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[5]); r = random.Random(SEED)
    last, length = (lambda w: w[-1]), (lambda w: len(w))
    ZL = lines(repo / "voynich_20261028/data/ZL3b-n.txt"); IT = lines(repo / "voynich_20261028/data/IT2a-n.txt")
    lat = [w for w in (clean(x) for x in bible_u(bib, "Latin")) if w]; ger = [w for w in (clean(x) for x in bible_u(bib, "German")) if w]
    latw = sorted({tuple(w) for w in lat})
    md = ["## T418e: do closing units stack in columns beyond whole words and first glyphs?\n",
          "Pairs: lower word (not first or last in its line) and the word above covering its last glyph (not first or last in its line); kept "
          f"when the words and their first glyphs differ. Null: lower words permuted within (page, fifth of line, parity class), {NPERM} "
          "permutations, filter reapplied.\n", "| Text | Layout | Pairs | Pair set | Same last glyph O/E | z | Same length O/E | z |",
          "|---|---|---:|---|---:|---:|---:|---:|"]
    ctl, res = True, {}
    for lg in "AB":
        LL = [l for l in ZL if l[0] == lg]
        for name, words, tag in (("Latin in the Voynich's lines", lat, "neg"), ("German in the Voynich's lines", ger, "neg"), ("Latin, 2% closing echo planted", lat, "pos")):
            P = collect(pour(LL, words), r)["above"]
            if tag == "pos": P = plant(P, latw, random.Random(SEED + 1))
            n, o, z = oe(P, r, last); n2, o2, z2 = oe(P, r, length)
            md.append(f"| {name} | {lg} | {n} | above | {o:.3f} | {z:.1f} | {o2:.3f} | {z2:.1f} |"); print(md[-1], file=sys.stderr, flush=True)
            if tag == "neg" and o >= 1.05 and z >= 3: ctl = False
            if tag == "pos" and z < 3: ctl = False
    for name, L in (("ZL", ZL), ("IT2a", IT)):
        for lg in "AB":
            C = collect([l for l in L if l[0] == lg], r)
            for k in ("above", "two_up", "other"):
                n, o, z = oe(C[k], r, last); n2, o2, z2 = oe(C[k], r, length); res[(name, lg, k)] = (o, z)
                md.append(f"| Voynich {name} | {lg} | {n} | {k} | {o:.3f} | {z:.1f} | {o2:.3f} | {z2:.1f} |"); print(md[-1], file=sys.stderr, flush=True)
    md += ["", f"Controls: {'pass' if ctl else 'FAIL'} (Bibles: not O/E >= 1.05 with z >= 3; planted 2% echo z >= 3; both layouts)."]
    for lg in "AB":
        sup = all(res[(n, lg, 'above')][0] >= 1.05 and res[(n, lg, 'above')][1] >= 3 and
                  res[(n, lg, 'above')][0] > max(res[(n, lg, 'two_up')][0], res[(n, lg, 'other')][0]) for n in ("ZL", "IT2a"))
        ref = all(res[(n, lg, 'above')][1] < 2 for n in ("ZL", "IT2a"))
        v = "control-failed" if not ctl else "supported (closings stack on their own)" if sup else "refuted (no closing echo beyond words and openings)" if ref else "undecided"
        md.append(f"- {lg}: above O/E ZL {res[('ZL', lg, 'above')][0]:.3f} (z {res[('ZL', lg, 'above')][1]:.1f}), IT2a {res[('IT2a', lg, 'above')][0]:.3f} "
                  f"(z {res[('IT2a', lg, 'above')][1]:.1f}): {v}.")
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
