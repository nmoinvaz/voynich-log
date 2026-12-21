"""T413d: is the head of a page a stronger display line than the heads of later paragraphs on it?
Scribe's process: a scribe who starts each page as a new sitting or a new entry writes its first line as a heading (more p/f
gallows, longer display words, F165, F206). If the display habit belongs to the paragraph instead, every paragraph's first line on
the page carries it equally. Then the page head is no session or entry start beyond an ordinary paragraph.
Falsifier: the page-first line is no more display-like than later paragraph-first lines of the same page.
Pages with 2+ paragraphs of 2+ lines (a one-line paragraph's first line is also its last). Measures per line, all its words:
m1 = share of glyph units that are p, f, cph or cfh; m2 = mean word length in glyph units. Per page d = m(page-first line) - mean
m(later paragraph-first lines); D = mean d over pages. Null: in each page a random paragraph-first line plays the page head (5000
draws); one-sided p for D above the null.
Controls: Latin Bible poured into the Voynich's lines (negative: p > .05 for both measures); the same with 25% of the page-first line's
words replaced by Latin words of 9+ letters (positive: p <= .005 for m2).
Rule, fixed before running. Per layout (A, B): supported (the page head is a display line beyond paragraph heads) if m1 or m2 has
p <= .005 in ZL and IT2a; refuted if both measures have p > .05 in both; else undecided. Control-failed if a control fails in either
layout. The lower tail and body-line levels are descriptive.
Usage: t413d_page_head.py REPO BIBLES WORK DL OUT.md"""
import collections, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t227_228 import bible_u  # noqa: E402
from t231_naibbe_hybrid import clean  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t356_vertical_word import pour  # noqa: E402

NDRAW, SEED, PLANT = 5000, 413, .25
PF = {"p", "f", "cph", "cfh"}


def heads(L):
    """page -> list of (first-line words) of paragraphs with 2+ lines, in order; body lines per page for reference."""
    paras, cur = [], []
    for l in L:
        if (l[4] or (cur and cur[-1][1] != l[1])) and cur: paras.append(cur); cur = []
        cur.append(l)
        if l[5]: paras.append(cur); cur = []
    if cur: paras.append(cur)
    out, body = collections.defaultdict(list), collections.defaultdict(list)
    first_para = {}
    for p in paras:
        pg = p[0][1]; first_para.setdefault(pg, p)
        if len(p) >= 2: out[pg].append([tuple(w) for w in p[0][2]])
        body[pg] += [[tuple(w) for w in l[2]] for l in p[1:]]
    # the page head must be the first paragraph of the page
    keep = {pg: hs for pg, hs in out.items() if len(hs) >= 2 and len(first_para[pg]) >= 2}
    return keep, body


def m1(ws): n = sum(len(w) for w in ws); return sum(g in PF for w in ws for g in w) / n if n else 0.0
def m2(ws): return sum(len(w) for w in ws) / len(ws) if ws else 0.0


def test(H, f, r):
    pages = sorted(H); vals = {pg: [f(h) for h in H[pg]] for pg in pages}
    def D(pick): return sum(v[k] - (sum(v) - v[k]) / (len(v) - 1) for v, k in zip((vals[p] for p in pages), pick)) / len(pages)
    obs = D([0] * len(pages)); null = [D([r.randrange(len(vals[p])) for p in pages]) for _ in range(NDRAW)]
    return obs, sum(null) / NDRAW, (1 + sum(n >= obs for n in null)) / (NDRAW + 1), (1 + sum(n <= obs for n in null)) / (NDRAW + 1)


def plant(L, lat9, r):
    out, seen = [], set()
    for lg, pg, ws, gaps, st, en in L:
        if pg not in seen: seen.add(pg); ws = [r.choice(lat9) if r.random() < PLANT else w for w in ws]
        out.append((lg, pg, ws, gaps, st, en))
    return out


if __name__ == "__main__":
    repo, bib, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[5]); r = random.Random(SEED)
    lat = [w for w in (clean(x) for x in bible_u(bib, "Latin")) if w]; lat9 = sorted({tuple(w) for w in lat if len(w) >= 9})
    ZL = lines(repo / "voynich_20261028/data/ZL3b-n.txt"); LZ = pour(ZL, lat)
    texts = [("Latin in the Voynich's lines", LZ, "neg"), ("Latin, long words planted in page heads", plant(LZ, lat9, random.Random(4134)), "pos"),
             ("Voynich ZL", ZL, "ZL"), ("Voynich IT2a", lines(repo / "voynich_20261028/data/IT2a-n.txt"), "IT2a")]
    md = ["## T413d: is the page head a stronger display line than later paragraph heads?\n",
          f"Pages with 2+ paragraphs of 2+ lines. D = page-first line minus the mean of later paragraph-first lines; null: a random "
          f"paragraph head plays the page head, {NDRAW} draws. m1 = p/f share of glyph units; m2 = mean word length.\n",
          "| Text | Layout | Pages | m1 page head / later heads / body | D m1 (null) | p (upper / lower) | m2 page head / later heads / body | D m2 (null) | p (upper / lower) |",
          "|---|---|---:|---|---|---|---|---|---|"]
    res, ctl = collections.defaultdict(dict), True
    for name, L, tag in texts:
        for lg in "AB":
            H, body = heads([l for l in L if l[0] == lg]); row = [f"| {name} | {lg} | {len(H)} |"]; ps = []
            for f in (m1, m2):
                ph = sum(f(H[p][0]) for p in H) / len(H); lh = sum(f(h) for p in H for h in H[p][1:]) / sum(len(H[p]) - 1 for p in H)
                bd = sum(f(b) for p in H for b in body[p]) / max(sum(len(body[p]) for p in H), 1)
                obs, nm, pu, pl = test(H, f, r); ps.append(pu)
                row.append(f" {ph:.3f} / {lh:.3f} / {bd:.3f} | {obs:+.3f} ({nm:+.3f}) | {pu:.4f} / {pl:.4f} |")
            md.append("".join(row)); print(md[-1], file=sys.stderr, flush=True); res[tag][lg] = ps
            if tag == "neg" and min(ps) <= .05: ctl = False
            if tag == "pos" and ps[1] > .005: ctl = False
    md += ["", f"Controls: {'pass' if ctl else 'FAIL'} (Latin p > .05 for both; planted long words p <= .005 for m2; both layouts)."]
    for lg in "AB":
        a, b = res["ZL"][lg], res["IT2a"][lg]
        sup = any(a[i] <= .005 and b[i] <= .005 for i in (0, 1)); ref = all(x > .05 for x in a + b)
        v = "control-failed" if not ctl else "supported (page head is a display line beyond paragraph heads)" if sup else \
            "refuted (page head like other paragraph heads)" if ref else "undecided"
        md.append(f"- {lg}: p m1 ZL {a[0]:.4f}, IT2a {b[0]:.4f}; m2 ZL {a[1]:.4f}, IT2a {b[1]:.4f}: {v}.")
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
