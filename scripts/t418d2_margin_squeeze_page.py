"""T418d2: T418d rerun with page inside the strata. Does the scribe squeeze the spaces as the pen nears the right margin?
Designed after T418d's negative control failed (shuffled marks read OR k1 1.4-1.6 because its strata pooled pages); no Voynich row of
T418d was computed. Everything else is T418d's: process, falsifier, gaps, positions, fill bins, controls and rule.
Scribe's process: a scribe who sees the margin coming and still has words to fit narrows the last spaces of the line; a narrow space is
what transcribers mark as uncertain (','). Squeezing predicts more uncertain spaces before a line's last word than mid-line, given the
glyph context, and more so in lines that ran fuller than the page's usual width.
Change: the Mantel-Haenszel strata are page x left last glyph x right first glyph x right word length (1-2, 3-4, 5+), so k1 gaps are
compared with mid gaps of the same page and context; the controls shuffle marks within the same cells.
Rule, fixed before running (as T418d). Supported if OR k1 has its CI above 1 in ZL and IT2a (A+B) and the hi/lo ratio of the k1 OR has
its CI above 1 in both; refuted if OR k1's CI upper end is below 1.2 in both; else undecided. Control-failed unless the negative reads
supported in at most 1 of 10, the squeeze plant in 8+ of 10 and the position-only plant in at most 2 of 10, in each transcription.
Usage: t418d2_margin_squeeze_page.py REPO BIBLES WORK DL OUT.md"""
import collections, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t418c_short_line_end import full_lines  # noqa: E402
from t418d_margin_squeeze import NBOOT, NRUN, OR, fmt, gaps, plant, reading, shuffled, summary  # noqa: E402

SEED = 41842


def pgaps(L, lgs=("A", "B"), short=False): return [[p, ps, f, (p,) + c, u] for p, ps, f, c, u in gaps(L, lgs, short)]


if __name__ == "__main__":
    repo, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[5]); r = random.Random(SEED)
    ZL = full_lines(repo / "voynich_20261028/data/ZL3b-n.txt"); IT = full_lines(repo / "voynich_20261028/data/IT2a-n.txt")
    hdr = ["| Text | Gaps | Uncertain rate mid / k2 / k1 | OR k1 (CI) | OR k2 (CI) | OR k1 hi / lo fill | hi / lo ratio (CI) | Reading |",
           "|---|---:|---|---|---|---|---|---|"]
    md = ["## T418d2: are spaces squeezed as the pen nears the right margin? (strata within page)\n",
          "Uncertain spaces (',') by gap position in non-final paragraph lines; Mantel-Haenszel odds ratios against mid-line gaps of the same "
          "page and context (left last glyph x right first glyph x right word length). CIs: pages resampled.\n",
          "### Controls (the Voynich's own gaps, marks shuffled within page and context)\n"] + hdr
    tally = collections.Counter()
    for name, L in (("ZL", ZL), ("IT2a", IT)):
        G = pgaps(L)
        for kind in ("negative", "squeeze plant", "position-only plant"):
            for k in range(NRUN):
                rr = random.Random(SEED + 100 * k + len(kind)); X = shuffled(G, rr)
                if kind != "negative": X = plant(X, rr, kind == "squeeze plant")
                S = summary(X, r, NBOOT // 2); tally[(name, kind)] += reading(S) == "supported"
                if k < 2: md.append(fmt(f"{name} {kind}, run {k + 1}", S))
                print(fmt(f"{name} {kind}, run {k + 1}", S), file=sys.stderr, flush=True)
    ctl = all(tally[(n, "negative")] <= 1 and tally[(n, "squeeze plant")] >= 8 and tally[(n, "position-only plant")] <= 2 for n in ("ZL", "IT2a"))
    md += ["", "Supported readings out of 10: " + ", ".join(f"{n} {k} {c}" for (n, k), c in tally.items()),
           f"\nControls: {'pass' if ctl else 'FAIL'} (negative at most 1, squeeze plant 8+, position-only plant at most 2, each transcription).\n",
           "### Voynich\n"] + hdr
    res = {}
    for name, L in (("ZL", ZL), ("IT2a", IT)):
        for lgs, lab in ((("A", "B"), "A+B (scored)"), (("A",), "A"), (("B",), "B")):
            S = summary(pgaps(L, lgs), r); md.append(fmt(f"Voynich {name}, {lab}", S)); print(md[-1], file=sys.stderr, flush=True)
            if lab.startswith("A+B"): res[name] = S
        G = pgaps(L, short=True); n1 = sum(g[1] == "k1" for g in G); u1 = sum(g[4] for g in G if g[1] == "k1")
        um = sum(g[4] for g in G if g[1] == "mid"); nm = sum(g[1] == "mid" for g in G)
        md.append(f"| Voynich {name}, short paragraph-final lines (descriptive) | {len(G)} | {um / max(nm, 1):.3f} / - / {u1 / max(n1, 1):.3f} | "
                  f"{OR(G, 'k1'):.2f} | | | | |")
    a, b = res["ZL"], res["IT2a"]
    if not ctl: v = "control-failed"
    elif reading(a) == reading(b) == "supported": v = "supported (spaces squeezed near the margin)"
    elif a["c1"][1] < 1.2 and b["c1"][1] < 1.2: v = "refuted (no squeezing at the line end)"
    else: v = "undecided"
    md += ["", f"- A+B: OR k1 ZL {a['k1']:.2f} ({a['c1'][0]:.2f} to {a['c1'][1]:.2f}), IT2a {b['k1']:.2f} ({b['c1'][0]:.2f} to {b['c1'][1]:.2f}); "
           f"hi/lo ZL {a['rat']:.2f} ({a['cr'][0]:.2f} to {a['cr'][1]:.2f}), IT2a {b['rat']:.2f} ({b['cr'][0]:.2f} to {b['cr'][1]:.2f}): {v}."]
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
