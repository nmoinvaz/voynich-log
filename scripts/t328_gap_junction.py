"""T328: does the word junction (previous word's last glyph -> next word's first glyph) hold across a drawing gap inside a line (ZL <->)?
A scribe writing one stream keeps it; a scribe who restarts after the gap breaks it, as at a line break.
Usage: t328_gap_junction.py REPO BIBLES WORK DL TRANSCRIPTION OUT.md"""
import collections, math, random, re, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402

NREF, NPERM, SEED = 200, 200, 328


def lines(path):
    """Paragraph lines as (layout, page, words, gap_before flags, para_start, para_end), as t130_133.zl_lines but keeping <-> positions."""
    lang, out = {}, []
    for raw in open(path, encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h: lang[h[1]] = h[2]; continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m: continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4]).replace("<->", ".GAP.")
        start, end = "<%>" in t or m[3] == "@", "<$>" in t
        t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")
        ws, gaps, g = [], [], False
        for x in t.split("."):
            if x == "GAP": g = True
            elif re.fullmatch(r"[a-z]+", x): ws.append(vx.glyphs(x)); gaps.append(g and bool(ws[:-1])); g = False
        if ws and lang.get(m[1]): out.append((lang[m[1]], m[1], ws, gaps, start, end))
    return out


def pairs(L):
    """Each pair: (kind, page, right_is_last, left glyph, right glyph). Kinds: space, gap, break (line end -> next line start, same paragraph)."""
    out = []
    for i, (lg, pg, ws, gaps, st, en) in enumerate(L):
        for k in range(1, len(ws)):
            out.append(("gap" if gaps[k] else "space", pg, k == len(ws) - 1, ws[k - 1][-1], ws[k][0]))
        if i + 1 < len(L) and not en and L[i + 1][1] == pg and not L[i + 1][4]:
            out.append(("break", pg, len(L[i + 1][2]) == 1, ws[-1][-1], L[i + 1][2][0][0]))
    return out


def mi(a, b):
    n = len(a); ca, cb, cab = collections.Counter(a), collections.Counter(b), collections.Counter(zip(a, b))
    return sum(c / n * math.log(c * n / (ca[x] * cb[y])) for (x, y), c in cab.items())


def z(P, r):
    """Junction MI z; the null permutes right glyphs within (page, right word last in line)."""
    A = [p[3] for p in P]; B = [p[4] for p in P]; st = collections.defaultdict(list)
    for i, p in enumerate(P): st[(p[1], p[2])].append(i)
    o = mi(A, B); nul = []
    for _ in range(NPERM):
        nb = B[:]
        for idx in st.values():
            v = [B[i] for i in idx]; r.shuffle(v)
            for i, x in zip(idx, v): nb[i] = x
        nul.append(mi(A, nb))
    return (o - statistics.mean(nul)) / (statistics.pstdev(nul) or 1e-9)


def same_oe(P, r):
    """Observed / expected share of pairs whose two glyphs are the same, expected from the same within-page permutation."""
    o = sum(p[3] == p[4] for p in P); st = collections.defaultdict(list)
    for p in P: st[(p[1], p[2])].append(p)
    e = []
    for _ in range(NPERM):
        k = 0
        for grp in st.values():
            v = [p[4] for p in grp]; r.shuffle(v); k += sum(p[3] == x for p, x in zip(grp, v))
        e.append(k)
    return o / max(statistics.mean(e), 1e-9)


def matched(gap, pool, r):
    """For each gap pair, a pair of the pool kind from the same page and the same right-last flag (without replacement while the page has enough)."""
    by = collections.defaultdict(list)
    for p in pool: by[(p[1], p[2])].append(p)
    need = collections.Counter((p[1], p[2]) for p in gap); out = []
    for (pg, last), k in sorted(need.items()):
        c = by.get((pg, last)) or by.get((pg, not last)) or []
        if c: out += r.sample(c, min(k, len(c))) + [r.choice(c) for _ in range(k - min(k, len(c)))]
    return out


def pct(v, q): v = sorted(v); return v[min(len(v) - 1, max(0, int(q * len(v))))]


if __name__ == "__main__":
    repo, src, outp = Path(sys.argv[1]).resolve(), sys.argv[5], Path(sys.argv[6])
    L = lines(repo / src); P = pairs(L); r = random.Random(SEED)
    gap = [p for p in P if p[0] == "gap"]; space = [p for p in P if p[0] == "space"]; brk = [p for p in P if p[0] == "break"]
    gp = {p[1] for p in gap}; space_g = [p for p in space if p[1] in gp]; brk_g = [p for p in brk if p[1] in gp]
    zg = z(gap, r); sg = same_oe(gap, r)
    zs, zb = [], []
    for i in range(NREF):
        zs.append(z(matched(gap, space_g, r), r)); zb.append(z(matched(gap, brk_g, r), r))
        if i % 20 == 19: print(f"ref {i + 1}: space median {statistics.median(zs):.2f}, break median {statistics.median(zb):.2f}", file=sys.stderr, flush=True)
    s5, s50, b50, b95 = pct(zs, .05), statistics.median(zs), statistics.median(zb), pct(zb, .95)
    ctl = s5 > b95
    if not ctl: verdict = "control-failed"
    elif zg >= s5 and zg > b95: verdict = "supported (the junction holds across the drawing gap)"
    elif zg <= b95 and zg < s5: verdict = "refuted (the gap breaks the junction like a line break)"
    else: verdict = "undecided (between the two references)"
    lay = collections.Counter(next(l[0] for l in L if l[1] == p[1]) for p in gap)
    md = [f"## T328: junction across a drawing gap ({src})\n",
          f"Gap pairs {len(gap)} (A {lay['A']}, B {lay['B']}) on {len(gp)} pages; reference pools on those pages: space {len(space_g)}, line break {len(brk_g)}. "
          f"Null permutes the right glyph within (page, right word last in line), {NPERM} permutations; {NREF} matched reference samples per kind.\n",
          "| Pairs | Junction z | Same glyph O/E |", "|---|---:|---:|",
          f"| Across a drawing gap | {zg:.2f} | {sg:.2f} |",
          f"| In-line space, matched samples: 5th pct / median | {s5:.2f} / {s50:.2f} | {same_oe(space_g, r):.2f} (all on gap pages) |",
          f"| Line break, matched samples: median / 95th pct | {b50:.2f} / {b95:.2f} | {same_oe(brk_g, r):.2f} (all on gap pages) |",
          f"\n- Control (references separate: space 5th pct > break 95th pct): {'pass' if ctl else 'FAIL'} ({s5:.2f} vs {b95:.2f}).",
          f"- Verdict: {verdict}\n"]
    outp.write_text("\n".join(md)); print("\n".join(md))
