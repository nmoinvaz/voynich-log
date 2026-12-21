"""T377: paragraph-end letter forms. T375 found that a line end turns r into m. A paragraph end is a stronger stop: does it use the
same end forms as a line end, or its own (the -in/-ey closings)? Given the rest of the word, glyph excess at paragraph-final words
against in-line use (as T375), its z against shuffling positions within each head, the correlation with the line-end excess vector,
and for each paragraph-end form the in-line glyph it replaces with an undo check (paragraph-final words used mid-line, as written and
after the swap). Control: Latin poured into the Voynich lines, plain and with final s written Z at paragraph ends (rate .8).
Usage: t377_paragraph_end_forms.py REPO BIBLES WORK DL TRANSCRIPTION OUT.md [NPERM]"""
import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t375_final_forms as F  # noqa: E402
from t227_228 import bible_u  # noqa: E402
from t231_naibbe_hybrid import clean  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t356_vertical_word import pour  # noqa: E402

NPERM, MINZ, MINEX, REPZ = 500, 5., .02, 3.


def tokens(L):
    out = []
    for lg, pg, ws, gaps, st, en in L:
        ws = [tuple(w) for w in ws]
        for j, w in enumerate(ws):
            if len(w) < 2: continue
            pos = ("gap" if gaps[j + 1] else "in") if j < len(ws) - 1 else ("para" if en else "line")
            out.append((w[:-1], w[-1], pos))
    return out


def undo(L, a, b):
    mid = collections.Counter(); edge = []
    for lg, pg, ws, gaps, st, en in L:
        ws = [tuple(w) for w in ws]
        if len(ws) > 2: mid.update(ws[1:-1])
        if en and len(ws[-1]) >= 2 and ws[-1][-1] == a: edge.append(ws[-1])
    return len(edge), sum(1 for w in edge if mid[w]) / max(len(edge), 1), sum(1 for w in edge if mid[w[:-1] + (b,)]) / max(len(edge), 1)


def measure(L, r, nperm):
    T = tokens(L); G = sorted({g for _, g, _ in T}); c, n = F.model(T)
    ex = {p: F.excess(T, p, c, n, G) for p in ("para", "line")}; null = collections.defaultdict(list); rc = []
    for _ in range(nperm):
        S = F.shuffled([t for t in T if t[2] in ("in", "para")], r) + [t for t in T if t[2] not in ("in", "para")]
        cs, ns = F.model(S); ep, _ = F.excess(S, "para", cs, ns, G)
        for g in G: null[g].append(ep[g])
        rc.append(F.corr(ex["line"][0], ep, G))
    z = {g: (ex["para"][0][g] - statistics.mean(null[g])) / (statistics.pstdev(null[g]) or 1e-9) for g in G}
    ro = F.corr(ex["line"][0], ex["para"][0], G); rz = (ro - statistics.mean(rc)) / (statistics.pstdev(rc) or 1e-9)
    forms = [g for g in G if z[g] >= MINZ and ex["para"][0][g] >= MINEX]; pairs = {}
    for a in forms:
        pr, k1, k2 = F.pairing([(h, g, "line" if p == "para" else p) for h, g, p in T if p != "line"], a, c, n, G)
        b = pr[0][1]; nb, keep, sw = undo(L, a, b); rnd = statistics.mean(undo(L, a, x)[2] for x in G if x not in (a, b))
        pairs[a] = (pr[:3], nb, keep, sw, rnd)
    return dict(G=G, ex=ex, z=z, rep=(ro, rz), forms=forms, pairs=pairs)


if __name__ == "__main__":
    repo, bib, src, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), sys.argv[5], Path(sys.argv[6])
    nperm = int(sys.argv[7]) if len(sys.argv) > 7 else NPERM; r = random.Random(377); L = lines(repo / src)
    B = pour(L, [w for w in (clean(x) for x in bible_u(bib, "Latin")) if w]); P = []
    for lg, pg, ws, gaps, st, en in B:
        ws = [tuple(w) for w in ws]
        if en and ws and ws[-1][-1] == "s" and r.random() < .8: ws[-1] = ws[-1][:-1] + ("Z",)
        P.append((lg, pg, ws, gaps, st, en))
    rows = [("Latin in the Voynich's lines", measure(B, r, nperm)), ("Latin, s planted as Z at paragraph ends", measure(P, r, nperm)),
            ("Voynich A+B", measure(L, r, nperm)), ("Voynich A", measure([l for l in L if l[0] == "A"], r, nperm)),
            ("Voynich B", measure([l for l in L if l[0] == "B"], r, nperm))]
    m0, m1, v = rows[0][1], rows[1][1], rows[2][1]
    ctl = not m0["forms"] and m1["forms"] == ["Z"] and m1["pairs"]["Z"][0][0][1] == "s"
    md = [f"## T377: paragraph-end letter forms ({src})\n", f"Excess at paragraph-final words against in-line use given the rest of the word; z against shuffling "
          f"paragraph-final and in-line labels within each head ({nperm} draws). Line-end vector as T375.\n",
          "| Text | Paragraph-final tokens | Top excess glyphs (excess, z) | Top deficits | Forms | Same as line end: r, z |", "|---|---:|---|---|---|---|"]
    for name, m in rows:
        G = m["G"]; top = sorted(G, key=lambda g: -m["ex"]["para"][0][g])[:3]; low = sorted(G, key=lambda g: m["ex"]["para"][0][g])[:3]
        md.append(f"| {name} | {m['ex']['para'][1]} | " + ", ".join(f"`{g}` {m['ex']['para'][0][g]:+.3f} ({m['z'][g]:.1f})" for g in top) + " | "
                  + ", ".join(f"`{g}` {m['ex']['para'][0][g]:+.3f} ({m['z'][g]:.1f})" for g in low) + f" | {' '.join(f'`{g}`' for g in m['forms']) or '—'} | "
                  f"{m['rep'][0]:+.2f}, {m['rep'][1]:.1f} |")
    md.append("")
    for name, m in rows:
        for a, (pr, nb, keep, sw, rnd) in m["pairs"].items():
            md.append(f"- {name}: `{a}` at paragraph ends replaces " + ", ".join(f"`{x}` {d:+.2f}" for d, x in pr) +
                      f"; undo `{a}` -> `{pr[0][1]}` on {nb} words: used mid-line {keep:.0%} as written, {sw:.0%} after (other partners {rnd:.0%})")
    vf = v["forms"]; own = [g for g in vf if g not in ("m",) and v["ex"]["line"][0][g] < MINEX]
    verdict = ("control-failed: the planted Z is not found and paired with s, or plain Latin shows a form" if not ctl else
               "refuted: no paragraph-end form" if not vf else
               f"supported: paragraph-end forms {' '.join(vf)}; " + ("same as line ends" if v["rep"][1] >= REPZ and not own else f"own forms {' '.join(own) or '—'}, line-end correlation z {v['rep'][1]:.1f}"))
    md += ["", f"- Rule, fixed before the run: a paragraph-end form is a glyph with excess >= {MINEX} of paragraph-final tokens at z >= {MINZ}. "
           "Control: plain Latin shows none, and the planted Z is the only form and pairs with s. Voynich A+B: refuted if none; supported otherwise, "
           f"described as line-end forms if the excess vectors correlate at z >= {REPZ} and every form is also in line-end excess (>= {MINEX}), else as "
           "own forms. Pairings, undo checks, A and B rows are exploratory.", f"- Verdict: {verdict}\n"]
    outp.write_text("\n".join(md)); print("\n".join(md))
