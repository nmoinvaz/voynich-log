"""T413b: is a line's last word picked to fit the space left?
Scribe's process: near the right margin a scribe who fits the line chooses the last word by its size (a short word, an abbreviation,
a filler) rather than as the pen leads. Every other word's first glyph is set by the previous word's last glyph (the junction,
STRUCTURE item 2). If the last word is chosen for its size, the junction into it weakens; if only its ending adapts (line-final m,
F383), the junction into it holds.
Falsifier: the junction into the last word is as strong as into mid-line words matched by page and word length.
Pairs (no drawing gap before the right word; lines of 3+ words): last = penultimate -> last word, in lines that are not a paragraph's
last line (they run to the margin); mid = word k-1 -> word k for 2 <= k <= n-2. Paragraph-last lines' last pairs are descriptive (no
space pressure: the line stops early). Junction = MI(left word's last glyph, right word's first glyph); z against permuting right glyphs
within page (100 permutations); excess = MI minus the null mean. Reference: 100 samples of mid pairs matched to the last pairs by page
and right-word length band (1-2, 3-4, 5-6, 7+ glyphs).
Controls: Latin Bible poured into the Voynich's lines (negative: z_last at or above the matched 5th percentile); the Voynich with 50% of
the margin lines' last words replaced by a word of the same glyph length from the same page (positive: z_last below the 5th pct).
Rule, fixed before running. Per transcription and layout (A, B): weaker if z_last < matched 5th pct and excess ratio (last / matched
median) < .5; as mid-line if z_last >= matched 5th pct; else between. Per layout: supported (last word picked to fit) if weaker in
ZL and IT2a; refuted if as mid-line in both; else undecided. Control-failed if either control fails in either layout.
Usage: t413b_last_word_junction.py REPO BIBLES WORK DL OUT.md"""
import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t227_228 import bible_u  # noqa: E402
from t231_naibbe_hybrid import clean  # noqa: E402
from t328_gap_junction import lines, mi, pct  # noqa: E402
from t356_vertical_word import pour  # noqa: E402

NPERM, NREF, SEED, PLANT = 100, 100, 413, .5


def band(w): n = len(w); return 0 if n <= 2 else 1 if n <= 4 else 2 if n <= 6 else 3


def pairs(L):
    """(kind, page, band of right word, left last glyph, right first glyph)."""
    out = []
    for lg, pg, ws, gaps, st, en in L:
        n = len(ws)
        if n < 3: continue
        for k in range(2, n):
            if gaps[k]: continue
            kind = ("plast" if en else "last") if k == n - 1 else "mid"
            out.append((kind, pg, band(ws[k]), ws[k - 1][-1], ws[k][0]))
    return out


def junction(P, r):
    A = [p[3] for p in P]; B = [p[4] for p in P]; st = collections.defaultdict(list)
    for i, p in enumerate(P): st[p[1]].append(i)
    o = mi(A, B); nul = []
    for _ in range(NPERM):
        nb = B[:]
        for idx in st.values():
            v = [B[i] for i in idx]; r.shuffle(v)
            for i, x in zip(idx, v): nb[i] = x
        nul.append(mi(A, nb))
    m = statistics.mean(nul); return (o - m) / (statistics.pstdev(nul) or 1e-9), o - m


def matched(target, pool, r):
    by = collections.defaultdict(list)
    for p in pool: by[(p[1], p[2])].append(p)
    need = collections.Counter((p[1], p[2]) for p in target); out = []
    for key, k in sorted(need.items()):
        c = by.get(key) or [p for b in range(4) for p in by.get((key[0], b), [])]
        if c: out += r.sample(c, min(k, len(c))) + [r.choice(c) for _ in range(k - min(k, len(c)))]
    return out


def run(L, r):
    P = pairs(L); last = [p for p in P if p[0] == "last"]; mid = [p for p in P if p[0] == "mid"]; pl = [p for p in P if p[0] == "plast"]
    zl, el = junction(last, r); zp, ep = junction(pl, r) if len(pl) > 30 else (float("nan"), float("nan"))
    ref = [junction(matched(last, mid, r), r) for _ in range(NREF)]
    zs = [x[0] for x in ref]; es = [x[1] for x in ref]; p5, p95 = pct(zs, .05), pct(zs, .95); med = statistics.median(es)
    ratio = el / med if med > 0 else float("nan")
    call = "weaker" if zl < p5 and ratio < .5 else "as mid-line" if zl >= p5 else "between"
    return dict(n=len(last), zl=zl, p5=p5, p95=p95, zmed=statistics.median(zs), ratio=ratio, call=call, npl=len(pl), zp=zp,
                same=sum(p[3] == p[4] for p in last) / max(len(last), 1), samem=sum(p[3] == p[4] for p in mid) / max(len(mid), 1))


def plant(L, r):
    """Replace PLANT of margin lines' last words with a same-length word from the same page."""
    bylen = collections.defaultdict(list)
    for lg, pg, ws, gaps, st, en in L:
        for w in ws: bylen[(pg, len(w))].append(w)
    out = []
    for lg, pg, ws, gaps, st, en in L:
        ws = list(ws)
        if len(ws) >= 3 and not en and r.random() < PLANT: ws[-1] = r.choice(bylen[(pg, len(ws[-1]))])
        out.append((lg, pg, ws, gaps, st, en))
    return out


if __name__ == "__main__":
    repo, bib, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[5]); r = random.Random(SEED)
    lat = [w for w in (clean(x) for x in bible_u(bib, "Latin")) if w]
    md = ["## T413b: is a line's last word picked to fit the space left?\n",
          f"Junction z into the last word of margin lines vs {NREF} samples of mid-line pairs matched by page and right-word length; "
          f"{NPERM} within-page permutations each.\n",
          "| Text | Layout | Last pairs | z last | Matched mid: 5th pct / median / 95th pct | Excess ratio | Call | Same glyph last / mid | Paragraph-last lines: n, z |",
          "|---|---|---:|---:|---|---:|---|---|---|"]
    calls, ctl = collections.defaultdict(dict), True
    ZL = lines(repo / "voynich_20261028/data/ZL3b-n.txt")
    texts = [("Latin in the Voynich's lines", pour(ZL, lat), "neg"), ("Voynich ZL, 50% of last words swapped by length", plant(ZL, random.Random(4131)), "pos"),
             ("Voynich ZL", ZL, "ZL"), ("Voynich IT2a", lines(repo / "voynich_20261028/data/IT2a-n.txt"), "IT2a")]
    for name, L, tag in texts:
        for lg in "AB":
            s = run([l for l in L if l[0] == lg], r)
            row = (f"| {name} | {lg} | {s['n']} | {s['zl']:.2f} | {s['p5']:.2f} / {s['zmed']:.2f} / {s['p95']:.2f} | {s['ratio']:.2f} | {s['call']} | "
                   f"{s['same']:.3f} / {s['samem']:.3f} | {s['npl']}, {s['zp']:.2f} |")
            md.append(row); print(row, file=sys.stderr, flush=True)
            if tag == "neg" and s["zl"] < s["p5"]: ctl = False
            if tag == "pos" and not s["zl"] < s["p5"]: ctl = False
            calls[tag][lg] = s["call"]
    md += ["", f"Controls: {'pass' if ctl else 'FAIL'} (Latin at or above the 5th pct; plant below it, both layouts)."]
    for lg in "AB":
        a, b = calls["ZL"][lg], calls["IT2a"][lg]
        v = "control-failed" if not ctl else "supported (last word picked to fit)" if a == b == "weaker" else \
            "refuted (the pen leads into the last word as elsewhere)" if a == b == "as mid-line" else "undecided"
        md.append(f"- {lg}: ZL {a}, IT2a {b}: {v}.")
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
