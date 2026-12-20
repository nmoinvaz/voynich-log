"""T343: were lines split by a plant stem written as two column blocks, each with its own left margin? If the block right of the stem
was written as a column, the first word after the gap ("post-gap opening") relates to the post-gap opening of the line above as line
openings relate to the opening above: a first-glyph link (MI z) and same-glyph avoidance (O/E < 1).
Usage: t343_stem_columns.py REPO BIBLES WORK DL TRANSCRIPTION OUT.md"""
import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t328_gap_junction import lines, mi, pct  # noqa: E402

NREF, NPERM, SEED = 200, 200, 343


def pairs(L):
    """Consecutive lines of one paragraph. post: first word after the first gap, in both lines. margin: line openings.
    same_pos: in two consecutive lines without gaps, words at the same index (index drawn from the post-gap indexes)."""
    post, margin, plain = [], [], []
    for i in range(1, len(L)):
        a, b = L[i - 1], L[i]
        if a[1] != b[1] or b[4] or a[5]: continue
        margin.append((b[1], a[2][0][0], b[2][0][0]))
        ga = next((k for k, g in enumerate(a[3]) if g), None); gb = next((k for k, g in enumerate(b[3]) if g), None)
        if ga is not None and gb is not None: post.append((b[1], a[2][ga][0], b[2][gb][0], gb))
        elif ga is None and gb is None: plain.append((b[1], a[2], b[2]))
    return post, margin, plain


def stats(P, r):
    """(MI z, same-glyph O/E, same-glyph z); the null permutes the lower glyph within the page."""
    A = [p[1] for p in P]; B = [p[2] for p in P]; st = collections.defaultdict(list)
    for i, p in enumerate(P): st[p[0]].append(i)
    o, os_ = mi(A, B), sum(x == y for x, y in zip(A, B)); nm, ns = [], []
    for _ in range(NPERM):
        nb = B[:]
        for idx in st.values():
            v = [B[i] for i in idx]; r.shuffle(v)
            for i, x in zip(idx, v): nb[i] = x
        nm.append(mi(A, nb)); ns.append(sum(x == y for x, y in zip(A, nb)))
    z = lambda o, n: (o - statistics.mean(n)) / (statistics.pstdev(n) or 1e-9)
    return z(o, nm), os_ / max(statistics.mean(ns), 1e-9), z(os_, ns)


def matched(post, pool, r):
    by = collections.defaultdict(list)
    for p in pool: by[p[0]].append(p)
    need = collections.Counter(p[0] for p in post); out = []
    for pg, k in sorted(need.items()):
        c = by.get(pg) or []
        if c: out += r.sample(c, min(k, len(c))) + [r.choice(c) for _ in range(k - min(k, len(c)))]
    return out


def same_pos(post, plain, r):
    """Same-index word pairs from unsplit consecutive lines on the same pages, one per post-gap pair, index as the post-gap word's."""
    by = collections.defaultdict(list)
    for p in plain: by[p[0]].append(p)
    out = []
    for pg, _, _, k in post:
        c = [p for p in by.get(pg, []) if len(p[1]) > k and len(p[2]) > k]
        if c: a = r.choice(c); out.append((pg, a[1][k][0], a[2][k][0]))
    return out


if __name__ == "__main__":
    repo, src, outp = Path(sys.argv[1]).resolve(), sys.argv[5], Path(sys.argv[6]); r = random.Random(SEED)
    L = lines(repo / src); post, margin, plain = pairs(L); pg = {p[0] for p in post}
    margin_g = [p for p in margin if p[0] in pg]; zp, op, zsp = stats(post, r)
    rm, rs = [], []
    for i in range(NREF):
        rm.append(stats(matched(post, margin_g, r), r)); rs.append(stats(same_pos(post, plain, r), r))
        if i % 20 == 19: print(f"ref {i + 1}", file=sys.stderr, flush=True)
    m5, m50 = pct([x[0] for x in rm], .05), statistics.median(x[0] for x in rm); s50, s95 = statistics.median(x[0] for x in rs), pct([x[0] for x in rs], .95)
    ctl = m50 >= 3 and m5 > s95
    if not ctl: verdict = "control-failed"
    elif zp >= m5 and op < 1 and zsp <= -2: verdict = "supported: post-gap openings behave like a left margin (column blocks)"
    elif zp <= s95 and op >= .9: verdict = "refuted: post-gap openings behave like same-position words, not a margin"
    else: verdict = "undecided"
    md = [f"## T343: stem-split lines as column blocks ({src})\n",
          f"Post-gap pairs (consecutive lines of a paragraph, both split by a gap; first word after each line's first gap): {len(post)} on {len(pg)} pages. "
          f"Null permutes the lower word's first glyph within the page, {NPERM} permutations; {NREF} matched reference samples.\n",
          "| Pairs | First-glyph link (MI z) | Same first glyph (O/E) | Same first glyph (z) |", "|---|---:|---:|---:|",
          f"| Post-gap openings | {zp:.2f} | {op:.2f} | {zsp:.1f} |",
          f"| Left-margin openings, matched samples: 5th pct / median | {m5:.2f} / {m50:.2f} | {statistics.median(x[1] for x in rm):.2f} (median) | {statistics.median(x[2] for x in rm):.1f} (median) |",
          f"| Same-position words in unsplit lines: median / 95th pct | {s50:.2f} / {s95:.2f} | {statistics.median(x[1] for x in rs):.2f} (median) | {statistics.median(x[2] for x in rs):.1f} (median) |",
          f"\n- Control (margin median z >= 3 and margin 5th pct > same-position 95th pct): {'pass' if ctl else 'FAIL'} ({m50:.2f}; {m5:.2f} vs {s95:.2f}).",
          f"- Verdict: {verdict}\n"]
    outp.write_text("\n".join(md)); print("\n".join(md))
