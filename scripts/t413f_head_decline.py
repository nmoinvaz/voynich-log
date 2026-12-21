"""T413f: after the page head, does the display of paragraph heads fade down the page?
Scribe's process: T413d found the page head carries more p/f gallows than later paragraph heads. Two writing habits give that. A
session start: the scribe writes one heading at the top of a page and every later paragraph head the same lesser way (a step). Fading
care: the display effort runs down as the page fills, so each later head is plainer than the one before (a slope).
Falsifier of the fading habit: among the later heads of a page, the p/f share does not fall with the paragraph's place.
Heads as T413d (pages' paragraphs of 2+ lines in order; the page head is index 0). Pages with 3+ such paragraphs. Measure m1 = p/f
share of the head line's glyph units (p, f, cph, cfh), as in T413d. Statistic K = sum over pages of sum over later-head pairs i < j
(i >= 1) of sign(m(j) - m(i)); a fade gives K < 0. Null: later heads' order permuted within the page (5000 draws); one-sided p (lower).
Controls: Latin Bible poured into the Voynich's lines (negative: p > .05); the same with each word of later head i replaced, with
probability .3 / i, by a Latin word holding p or f (positive: p <= .01).
Rule, fixed before running. Per layout (A, B): fading if p <= .01 in ZL and IT2a; a step (no fade) if p > .05 in both; else undecided.
Control-failed if a control fails in either layout. Mean m1 by paragraph place and by recto/verso is descriptive.
Usage: t413f_head_decline.py REPO BIBLES WORK DL OUT.md"""
import collections, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t227_228 import bible_u  # noqa: E402
from t231_naibbe_hybrid import clean  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t356_vertical_word import pour  # noqa: E402
from t413d_page_head import heads, m1  # noqa: E402

NDRAW, SEED = 5000, 413


def K(vals):
    return sum((v[j] > v[i]) - (v[j] < v[i]) for v in vals for i in range(1, len(v)) for j in range(i + 1, len(v)))


def test(H, r):
    vals = [[m1(h) for h in H[p]] for p in sorted(H) if len(H[p]) >= 3]
    obs = K(vals); null = []
    for _ in range(NDRAW):
        nv = []
        for v in vals:
            rest = v[1:]; r.shuffle(rest); nv.append([v[0]] + rest)
        null.append(K(nv))
    return len(vals), obs, sum(null) / NDRAW, (1 + sum(n <= obs for n in null)) / (NDRAW + 1)


def plant(L, latpf, r):
    """Replace words of later paragraph heads (2+ line paragraphs) with p/f Latin words, probability .3 / index."""
    paras, cur = [], []
    for i, l in enumerate(L):
        if (l[4] or (cur and L[cur[-1]][1] != l[1])) and cur: paras.append(cur); cur = []
        cur.append(i)
        if l[5]: paras.append(cur); cur = []
    if cur: paras.append(cur)
    idx, cnt = {}, collections.Counter()
    for p in paras:
        if len(p) >= 2: pg = L[p[0]][1]; idx[p[0]] = cnt[pg]; cnt[pg] += 1
    out = []
    for i, (lg, pg, ws, gaps, st, en) in enumerate(L):
        k = idx.get(i, 0)
        if k >= 1: ws = [r.choice(latpf) if r.random() < .3 / k else w for w in ws]
        out.append((lg, pg, ws, gaps, st, en))
    return out


if __name__ == "__main__":
    repo, bib, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[5]); r = random.Random(SEED)
    lat = [w for w in (clean(x) for x in bible_u(bib, "Latin")) if w]; latpf = sorted({tuple(w) for w in lat if "p" in w or "f" in w})
    ZL = lines(repo / "voynich_20261028/data/ZL3b-n.txt"); LZ = pour(ZL, lat)
    texts = [("Latin in the Voynich's lines", LZ, "neg"), ("Latin, p/f words fading through later heads", plant(LZ, latpf, random.Random(4136)), "pos"),
             ("Voynich ZL", ZL, "ZL"), ("Voynich IT2a", lines(repo / "voynich_20261028/data/IT2a-n.txt"), "IT2a")]
    md = ["## T413f: does the display of paragraph heads fade down the page after the page head?\n",
          f"Pages with 3+ paragraphs of 2+ lines. K = concordance of later heads' p/f share with their place (negative = fading); null "
          f"permutes later heads within the page, {NDRAW} draws.\n",
          "| Text | Layout | Pages | K | Null mean | p (fade) | Mean p/f share by head place 0 / 1 / 2 / 3 / 4+ (n) |", "|---|---|---:|---:|---:|---:|---|"]
    res, ctl, desc = collections.defaultdict(dict), True, []
    for name, L, tag in texts:
        for lg in "AB":
            H, _ = heads([l for l in L if l[0] == lg]); n, obs, nm, p = test(H, r)
            by = collections.defaultdict(list)
            for pg in H:
                if len(H[pg]) >= 3:
                    for i, h in enumerate(H[pg]): by[min(i, 4)].append(m1(h))
            prof = " / ".join(f"{sum(by[i]) / len(by[i]):.3f} ({len(by[i])})" if by[i] else "-" for i in range(5))
            md.append(f"| {name} | {lg} | {n} | {obs} | {nm:.1f} | {p:.4f} | {prof} |"); print(md[-1], file=sys.stderr, flush=True)
            res[tag][lg] = p
            if tag == "neg" and p <= .05: ctl = False
            if tag == "pos" and p > .01: ctl = False
            if tag in ("ZL", "IT2a"):
                for side in "rv":
                    hs = [H[pg][0] for pg in H if pg.rstrip("0123456789")[-1] == side]
                    if hs: desc.append(f"| {name} | {lg} | {'recto' if side == 'r' else 'verso'} | {len(hs)} | {sum(m1(h) for h in hs) / len(hs):.3f} |")
    md += ["", f"Controls: {'pass' if ctl else 'FAIL'} (Latin p > .05; planted fade p <= .01; both layouts)."]
    for lg in "AB":
        a, b = res["ZL"][lg], res["IT2a"][lg]
        v = "control-failed" if not ctl else "fading" if a <= .01 and b <= .01 else "a step (no fade after the page head)" if a > .05 and b > .05 else "undecided"
        md.append(f"- {lg}: p ZL {a:.4f}, IT2a {b:.4f}: {v}.")
    md += ["", "Page heads by side of the leaf (pages with 2+ heads, descriptive):\n", "| Text | Layout | Side | Pages | p/f share |", "|---|---|---|---:|---:|"] + desc
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
