"""T413c: does the writing drift the same way down every page (one sitting per page)?
Scribe's process: a scribe who writes each page in one sitting starts it fresh (newly cut quill, full inkwell, a new look at the
exemplar or key) and tires, speeds up or wears his pen toward the bottom. Then glyph use shifts in the same direction from the top to
the bottom of most pages. Local drift (copying from recent lines, F288; page style, F254) shifts pages in random directions instead.
Falsifier: the top-to-bottom differences of the pages point in no common direction (sign-flip test).
Lines: paragraph lines with no drawing gap and 3+ words; a paragraph's first two lines and its last line are left out (display
register, F165; short last lines, T408). Pages with 4+ such body lines; top half vs bottom half (middle line dropped if odd). Inner
words only (first and last word of each line left out). Per page d = glyph shares (20 commonest glyph units) bottom minus top.
Statistic S = sum over glyphs of t^2, t = mean d / (sd / sqrt pages); null flips the sign of whole pages (5000 flips). Secondary:
mean word length (glyphs), bottom minus top, same flip test.
Controls: Latin Bible poured into the Voynich's lines (negative: p > .05); the same with each inner word's e turned into i with
probability .3 t, t the line's relative place among the page's body lines (positive: p <= .01).
Rule, fixed before running. Per layout (A, B): consistent drift down the page if p <= .01 in ZL and IT2a; none if p > .05 in both;
else undecided. Control-failed if a control fails in either layout. Word length and the glyphs that move are descriptive.
Usage: t413c_page_session.py REPO BIBLES WORK DL OUT.md"""
import collections, math, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t227_228 import bible_u  # noqa: E402
from t231_naibbe_hybrid import clean  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t356_vertical_word import pour  # noqa: E402

NFLIP, SEED, PLANT = 5000, 413, .3


def body(L):
    """page -> body lines in order (word lists), using paragraph position."""
    paras, cur = [], []
    for l in L:
        if (l[4] or (cur and cur[-1][1] != l[1])) and cur: paras.append(cur); cur = []
        cur.append(l)
        if l[5]: paras.append(cur); cur = []
    if cur: paras.append(cur)
    out = collections.defaultdict(list)
    for p in paras:
        for i, l in enumerate(p):
            if 2 <= i <= len(p) - 2 and not any(l[3]) and len(l[2]) >= 3: out[l[1]].append([tuple(w) for w in l[2]])
    return {pg: ls for pg, ls in out.items() if len(ls) >= 4}


def halves(ls): h = len(ls) // 2; return ls[:h], ls[len(ls) - h:]


def diffs(B, glyphs):
    D, WL = [], []
    for pg, ls in sorted(B.items()):
        top, bot = halves(ls); v = []
        for part in (top, bot):
            ws = [w for l in part for w in l[1:-1]]; c = collections.Counter(g for w in ws for g in w); n = sum(c.values()) or 1
            v.append(([c[g] / n for g in glyphs], statistics.mean(len(w) for w in ws) if ws else 0))
        D.append([b - a for a, b in zip(v[0][0], v[1][0])]); WL.append(v[1][1] - v[0][1])
    return D, WL


def stat(D, s):
    n = len(D); S, ts = 0.0, []
    for g in range(len(D[0])):
        x = [d[g] * k for d, k in zip(D, s)]; m = sum(x) / n; sd = math.sqrt(max(sum(v * v for v in x) / n - m * m, 0)) or 1e-12
        t = m / (sd / math.sqrt(n)); ts.append(t); S += t * t
    return S, ts


def flip_test(D, WL, r):
    one = [1] * len(D); S, ts = stat(D, one); w0 = sum(WL) / len(WL)
    ge = gw = 0
    for _ in range(NFLIP):
        s = [r.choice((1, -1)) for _ in D]
        ge += stat(D, s)[0] >= S; gw += abs(sum(x * k for x, k in zip(WL, s)) / len(WL)) >= abs(w0)
    return S, ts, (ge + 1) / (NFLIP + 1), w0, (gw + 1) / (NFLIP + 1)


def plant(L, r):
    """Latin lines with e -> i in inner words of body lines, probability PLANT * relative place among the page's body lines."""
    B = body(L); out = []; seen = collections.Counter(); nb = {pg: len(ls) for pg, ls in B.items()}
    keys = {pg: {tuple(map(tuple, l)) for l in ls} for pg, ls in B.items()}
    for lg, pg, ws, gaps, st, en in L:
        k = tuple(map(tuple, ws))
        if pg in keys and k in keys[pg]:
            t = seen[pg] / max(nb[pg] - 1, 1); seen[pg] += 1
            ws = [w if j in (0, len(ws) - 1) or r.random() >= PLANT * t else tuple("i" if c == "e" else c for c in w) for j, w in enumerate(ws)]
        out.append((lg, pg, ws, gaps, st, en))
    return out


if __name__ == "__main__":
    repo, bib, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[5]); r = random.Random(SEED)
    lat = [w for w in (clean(x) for x in bible_u(bib, "Latin")) if w]
    ZL = lines(repo / "voynich_20261028/data/ZL3b-n.txt"); LZ = pour(ZL, lat)
    texts = [("Latin in the Voynich's lines", LZ, "neg"), ("Latin, e -> i rising down the page", plant(LZ, random.Random(4133)), "pos"),
             ("Voynich ZL", ZL, "ZL"), ("Voynich IT2a", lines(repo / "voynich_20261028/data/IT2a-n.txt"), "IT2a")]
    md = ["## T413c: does the writing drift the same way down every page?\n",
          f"Body lines (no paragraph first two or last line, no drawing gap), top half vs bottom half of each page; inner words. "
          f"S = sum of squared t over the 20 commonest glyph units; {NFLIP} page sign flips.\n",
          "| Text | Layout | Pages | S | p | Word length, bottom - top (glyphs) | p | Glyphs moving most (t) |", "|---|---|---:|---:|---:|---:|---:|---|"]
    res, ctl = collections.defaultdict(dict), True
    for name, L, tag in texts:
        for lg in "AB":
            LL = [l for l in L if l[0] == lg]; c = collections.Counter(g for l in LL for w in l[2] for g in w)
            glyphs = [g for g, _ in c.most_common(20)]; B = body(LL); D, WL = diffs(B, glyphs)
            S, ts, p, w0, pw = flip_test(D, WL, r)
            top = sorted(zip(glyphs, ts), key=lambda x: -abs(x[1]))[:4]
            row = f"| {name} | {lg} | {len(D)} | {S:.1f} | {p:.4f} | {w0:+.3f} | {pw:.4f} | " + ", ".join(f"{''.join(g)} {t:+.1f}" for g, t in top) + " |"
            md.append(row); print(row, file=sys.stderr, flush=True); res[tag][lg] = p
            if tag == "neg" and p <= .05: ctl = False
            if tag == "pos" and p > .01: ctl = False
    md += ["", f"Controls: {'pass' if ctl else 'FAIL'} (Latin p > .05; planted drift p <= .01; both layouts)."]
    for lg in "AB":
        a, b = res["ZL"][lg], res["IT2a"][lg]
        v = "control-failed" if not ctl else "consistent drift down the page" if a <= .01 and b <= .01 else \
            "no consistent drift" if a > .05 and b > .05 else "undecided"
        md.append(f"- {lg}: p ZL {a:.4f}, IT2a {b:.4f}: {v}.")
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
