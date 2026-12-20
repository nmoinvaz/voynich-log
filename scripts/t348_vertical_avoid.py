"""T348: do words avoid the first glyph of the word straight above them, or only post-gap openings? Pairs, consecutive lines of one paragraph:
  margin    line openings (positive control: strong same-glyph avoidance)
  postgap   first word after each line's first gap (T343)
  above     lines with no gap: each non-first lower word against the upper word whose glyph span covers its start offset
  same_idx  lines with no gap: word at the same index (reference)
  shifted   as above, the upper word taken half a line to the right (reference: no vertical contact)
Same-first-glyph O/E and z, the null permuting the lower glyph within the page (and within non-first words for above/same_idx/shifted).
Scored on two random halves of the pages.
Usage: t348_vertical_avoid.py REPO BIBLES WORK DL TRANSCRIPTION OUT.md"""
import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t328_gap_junction import lines  # noqa: E402

NPERM, SEED = 1000, 348


def offsets(ws):
    o, x = [], 0
    for w in ws: o.append(x); x += len(w) + 1
    return o, x - 1


def cover(ws, off, at):
    k = 0
    while k + 1 < len(ws) and off[k + 1] <= at: k += 1
    return k


def pairs(L):
    out = collections.defaultdict(list)
    for i in range(1, len(L)):
        a, b = L[i - 1], L[i]
        if a[1] != b[1] or b[4] or a[5]: continue
        out["margin"].append((b[1], a[2][0][0], b[2][0][0]))
        ga = next((k for k, g in enumerate(a[3]) if g), None); gb = next((k for k, g in enumerate(b[3]) if g), None)
        if ga is not None and gb is not None: out["postgap"].append((b[1], a[2][ga][0], b[2][gb][0]))
        if any(a[3]) or any(b[3]): continue
        oa, na = offsets(a[2]); ob, _ = offsets(b[2])
        for k in range(1, len(b[2])):
            out["above"].append((b[1], a[2][cover(a[2], oa, ob[k])][0], b[2][k][0]))
            if k < len(a[2]): out["same_idx"].append((b[1], a[2][k][0], b[2][k][0]))
            out["shifted"].append((b[1], a[2][cover(a[2], oa, (ob[k] + na // 2) % (na + 1))][0], b[2][k][0]))
    return out


def same(P, r):
    A = [p[1] for p in P]; B = [p[2] for p in P]; st = collections.defaultdict(list)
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
    P = pairs(L); res = {}
    for kind in ("margin", "postgap", "above", "same_idx", "shifted"):
        for h in (0, 1): res[(kind, h)] = same([p for p in P[kind] if half[p[0]] == h], r)
        res[(kind, "all")] = same(P[kind], r)
    ok = all(res[("margin", h)][1] <= .5 and res[("margin", h)][2] <= -5 for h in (0, 1))
    gen = all(res[("above", h)][1] <= .85 and res[("above", h)][2] <= -3 for h in (0, 1))
    blk = all((res[("above", h)][1] >= .95 or res[("above", h)][2] > -2) and res[("postgap", h)][1] <= .8 and res[("postgap", h)][2] <= -2 for h in (0, 1))
    verdict = ("control-failed: margin openings do not show avoidance in both halves" if not ok else
               "general: words avoid the first glyph of the word straight above them" if gen else
               "block-specific: only post-gap openings avoid the glyph above; other words do not" if blk else "undecided")
    names = dict(margin="Line openings (control)", postgap="Post-gap openings", above="Word straight above (no-gap lines)",
                 same_idx="Same word index (no-gap lines)", shifted="Word half a line to the right (no-gap lines)")
    md = [f"## T348: same first glyph as the word above ({src})\n",
          f"Consecutive lines of one paragraph. Same-first-glyph O/E and z; the null permutes the lower word's first glyph within the page, "
          f"{NPERM} permutations. Pages split at random into halves (seed {SEED}).\n",
          "| Pairs | n | O/E | z | Half 1: O/E, z | Half 2: O/E, z |", "|---|---:|---:|---:|---|---|"]
    for kind in names:
        n, o, z = res[(kind, "all")]; a, b = res[(kind, 0)], res[(kind, 1)]
        md.append(f"| {names[kind]} | {n} | {o:.2f} | {z:.1f} | {a[1]:.2f}, {a[2]:.1f} | {b[1]:.2f}, {b[2]:.1f} |")
    md += ["", "- Rule, fixed before the run: control passes if line openings reach O/E <= 0.5 and z <= -5 in both halves. General if the word "
           "straight above gives O/E <= 0.85 and z <= -3 in both halves; block-specific if it gives O/E >= 0.95 or z > -2 in both halves while "
           "post-gap openings give O/E <= 0.8 and z <= -2 in both; else undecided.", f"- Verdict: {verdict}\n"]
    outp.write_text("\n".join(md)); print("\n".join(md))
