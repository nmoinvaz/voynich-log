"""T571 tables and graph. Usage: t571_report.py results/t571 REPO BIBLES DL"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402

out = Path(sys.argv[1]).resolve()
argv, sys.argv = sys.argv, ["", sys.argv[2], sys.argv[3], ".", sys.argv[4]]
import scorecard as SC  # noqa: E402
import t448_abbreviated_latin as T448  # noqa: E402
sys.argv = argv
RES = json.loads((out / "t571.json").read_text())
med, voy, runs = statistics.median, RES["voynich"], RES["runs"]
ARMS, SEEDS = list(RES["q_shares"]), range(840, 845)
share = {t: a / b for t, (a, b) in RES["q_shares"].items()}
texts = {(t, L): [runs[f"{t}_{L}_seed{s}"] for s in SEEDS] for t in ARMS for L in "BA"}
name = lambda t: f"{t} (r2)" if t == "gamma1" else t
gate = lambda k: (lambda x: x["gates"][k])
trait = lambda k: (lambda x: x["t448"][k][0] if k == "drift" else x["t448"][k])
COLS = [("Edge excess (gates)", gate("edge"), "{:+.3f}"), ("Edge MI (T448)", trait("edge"), "{:+.3f}"), ("R", trait("R"), "{:.3f}"),
        ("Types per 10k", trait("types"), "{:,.0f}"), ("Singletons", gate("single"), "{:.1%}"), ("Split share", lambda x: x["split"], "{:.1%}"),
        ("h2 chars", gate("h2c"), "{:.3f}"), ("h2 glyphs", gate("h2g"), "{:.3f}")]


def table(cols, reader=True):
    md = ["| Text | " + " | ".join(c[0] for c in cols) + (" | Reader, lowest |" if reader else " |"),
          "|---|" + "---:|" * (len(cols) + reader)]
    for L in "BA":
        md.append(f"| Voynich {L} | " + " | ".join(f.format(g(voy[L])) for _, g, f in cols) + (" | - |" if reader else " |"))
        md += [f"| {L}, y to {name(t)} | " + " | ".join(f.format(med(map(g, texts[t, L]))) for _, g, f in cols)
               + (f" | {min(x['recovered'] for x in texts[t, L]):.2%} |" if reader else " |") for t in ARMS]
    return md


md = ["## T571: does r2's coupling ride on sending y to a table that opens with q?", "",
      "T535's scribe (six tables) with only the chart's y entry changed. Plaintext: Latin Bible, `vx.bible`, the first 60,000 words "
      "(Genesis on); 56,000 letters used. Medians over seeds 840-844; the reader is the lowest.", "",
      f"Verdict: **{RES['verdict']}**. Spearman rho of B edge excess against q-opening share: {RES['rho']['B']:+.2f} "
      f"(A, reported only: {RES['rho']['A']:+.2f}). y to alpha keeps {RES['keep']:.1%} of r2's B edge.", "",
      "### B edge excess and the two shares it could follow", "",
      "| y to | q-opening spellings | Cards (s 2) | B edge | of r2 | of Voynich B | A edge | of r2 | of Voynich A |",
      "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
CARDS = dict(zip(ARMS, (44, 4, 1, 1, 1, 1)))
for t in ARMS:
    cells = [f"| {name(t)} | {share[t]:.1%} | {CARDS[t]}"]
    for L in "BA":
        e = RES["edge"][L][t]
        cells += [f"{e:+.3f}", f"{e / RES['edge'][L]['gamma1']:.1%}", f"{e / voy[L]['gates']['edge']:.1%}"]
    md.append(" | ".join(cells) + " |")
md += ["", "### Edge excess per seed (840-844)", "", "| y to | B | A |", "|---|---|---|"]
md += [f"| {name(t)} | " + " | ".join(", ".join(f"{x['gates']['edge']:+.3f}" for x in texts[t, L]) for L in "BA") + " |" for t in ARMS]
md += ["", "### Medians", ""] + table(COLS)
fmts = {"edge": "{:+.3f}", "R": "{:.2f}", "reset": "{:.2f}", "wordmi": "{:+.3f}", "near": "{:+.1%}", "oneedit": "{:.1%}",
        "halves": "{:+.3f}", "drift": "{:+.2f}", "types": "{:,.0f}", "MF": "{:+.3f}", "CV": "{:+.3f}", "Rlast": "{:+.3f}"}
md += ["", "### The 12 T448 traits", ""] + table([(SC.LABEL[k], trait(k), fmts[k]) for k in T448.KEYS], reader=False)
md += ["", "### Traits missed (of 12)", "", "| Text | Median | Per seed |", "|---|---:|---|"]
md += [f"| {L}, y to {name(t)} | {med(len(x['misses']) for x in texts[t, L]):g} | "
       + "; ".join(", ".join(x["misses"]) or "none" for x in texts[t, L]) + " |" for L in "BA" for t in ARMS]
md += ["", "## Reading (exploratory, decides nothing)", "",
       "- y to gamma1 couples well above every other arm, in both sections and on every seed.",
       "- alpha, the other q-heavy table, loses 31% of r2's B edge. It is also the table the deck gives on 44 of 52 cards, so this "
       "arm mixes both readings.",
       "- gamma2 opens the fewest spellings with q and couples as much as alpha. Without it the five other arms rank almost as the "
       "q share does; with it rho is +0.64. The q share alone does not order the arms.",
       "- gamma1 and gamma2 are both one-card tables and differ by 0.077 bits, so rarity alone does not explain the coupling either.",
       "- Even the lowest arm keeps about half of r2's B edge. No arm leaves y to the cards, so the share carried by the other four "
       "chart entries is not measured here."]
(out / "t571.md").write_text("\n".join(md) + "\n")
print("\n".join(md))

COL = {"B": dg.SERIES[0], "A": dg.SERIES[1]}
svg = dg.Svg(860)
dg.caption(svg, 16, 24, "Junction coupling against how often the table after y opens with q",
           "T535's scribe, one arm per table named after y. Markers: median of five seeds; small dots: each seed. Dashed: the Voynich.")
dg.legend(svg, 840, 62, [("section B", COL["B"]), ("section A", COL["A"])])
x, y, w, h = 76, 92, 720, 340
top = 1.15 * max([voy["B"]["gates"]["edge"]] + [t["gates"]["edge"] for v in texts.values() for t in v])
X, Y = dg.axes(svg, x, y, w, h, (0, .55), (0, top), "first-half and whole-word spellings of the table after y that open with q",
               "edge MI excess over shuffled (bits)", xfmt=lambda v: f"{v:.0%}", yfmt="{:.2f}".format)
for L in "BA":
    v = voy[L]["gates"]["edge"]
    svg.add(f'<line x1="{x}" y1="{Y(v):.1f}" x2="{x + w}" y2="{Y(v):.1f}" stroke="{COL[L]}" stroke-width="1.5" stroke-dasharray="6 4"/>')
    svg.text(X(.25), Y(v) - 4, f"Voynich {L} {v:+.3f}", size=10, fill=dg.INK, anchor="middle")
# tables with nearly the same share sit side by side
nudge = {"gamma2": -14, "beta1": -4, "beta3": 6, "beta2": 16}
for L in "BA":
    for t in ARMS:
        px = X(share[t]) + nudge.get(t, 0)
        for val in (r["gates"]["edge"] for r in texts[t, L]): svg.add(f'<circle cx="{px:.1f}" cy="{Y(val):.1f}" r="2" fill="{dg.INK_SOFT}"/>')
        dg.marker(svg, "circle", px, Y(RES["edge"][L][t]), COL[L], f"y to {t}, {L}: {RES['edge'][L][t]:+.3f}")
for t in ARMS:
    px, low = X(share[t]) + nudge.get(t, 0), min(r["gates"]["edge"] for L in "BA" for r in texts[t, L])
    row = list(nudge).index(t) % 2 if t in nudge else 0
    svg.text(px, Y(low) + 16 + 12 * row, name(t), size=11, fill=dg.INK, anchor="middle")
e = RES["edge"]["B"]["alpha"]
dg.callout(svg, X(share["alpha"]), Y(e), f"y to alpha keeps {RES['keep']:.0%} of r2", dx=-40, dy=-40)
dg.better_hint(svg, x, y, w, h, "right", label="toward Voynich")
height = dg.footnote(svg, ["scripts/t571_y_to_q.py on T535's scribe", "Latin Bible, first 56,000 letters"], dg.host_specs(),
                     ["not a blind design: the hypothesis came from T570"], y + h + 40, "github.com/nmoinvaz/voynich-log")
(out / "t571.svg").write_text(svg.finish(height))
