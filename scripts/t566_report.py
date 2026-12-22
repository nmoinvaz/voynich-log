"""T566 tables and graph. Usage: t566_report.py results/t566 REPO BIBLES DL"""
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
load = lambda p: json.loads((out.parent / p).read_text())
G, H, VER, RES = (load(f"t566/{n}.json") for n in ("grid", "hidden", "verdict", "t566"))
T535, T565 = load("t535/t535.json")["runs"], load("t565/verdict.json")
med, voy, K = statistics.median, RES["voynich"], RES["chosen"]
(out / "hidden.json").write_text(json.dumps({n: x | {"missed": T448.misses(x["t448"], voy["B"]["t448"])} for n, x in H.items()}, indent=1) + "\n")
H = load("t566/hidden.json")

groups = [(f"B k {k}, fit", "B", [G[f"B_k{k}_seed{i}"] for i in range(480, 483)]) for k in (4, 3)]
groups += [(f"{L} k {K}, verdict", L, [VER[f"{L}_k{K}_seed{i}"] for i in range(810, 815)]) for L in "BA"]
trait = lambda k: (lambda x: x["t448"][k][0] if k == "drift" else x["t448"][k])
gate = lambda k: (lambda x: x["gates"][k])
rec = lambda xs: f"{min(x['recovered'] for x in xs):.2%}"


def table(cols, voy_get=None, last=()):
    """cols: (head, getter, format); medians over each group's texts."""
    md = ["| Text | " + " | ".join(c[0] for c in cols) + " |", "|---|" + "---:|" * len(cols)]
    for L in "BA":
        md.append(f"| Voynich {L} | " + " | ".join(f.format(g(voy[L])) if h not in last else "-" for h, g, f in cols) + " |")
    for label, _, xs in groups:
        md.append(f"| {label} | " + " | ".join(rec(xs) if h == "Reader, lowest" else f.format(med(map(g, xs))) for h, g, f in cols) + " |")
    return md


md = ["## T566: T565's scribe with the r2 chart redrawn over the tables he keeps", "",
      "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used. r .05, h .4, f .08. "
      "Medians over seeds (fit 480-482, verdict 810-814); the reader is the lowest.", "",
      f"Verdict: **{RES['verdict']}**; picked k: {K}.", "",
      "r2 comes from no counts: it is one `random.Random(4662)` draw of a table for each last-glyph class, picked among six "
      "charts on Voynich A in T466. The redraw repeats that draw over the kept tables.", "",
      "| k | y | n | l | r | other |", "|---:|---|---|---|---|---|"]
md += [f"| {k} | " + " | ".join(c[g] for g in ("y", "n", "l", "r", "other")) + " |" for k, c in RES["charts"].items()]
md += ["", "### Vocabulary, h2 and reader", ""]
md += table([("Types per 10k", trait("types"), "{:,.0f}"), ("Singletons", gate("single"), "{:.1%}"), ("Split share", lambda x: x["split"], "{:.1%}"),
             ("h2 chars", gate("h2c"), "{:.3f}"), ("h2 glyphs", gate("h2g"), "{:.3f}"), ("Reader, lowest", None, "")], last=("Reader, lowest",))
md += ["", "### Edge and R", "", "| Text | Edge excess (gates) | of Voynich | Edge MI (T448) | R | Seeds with Edge MI in band | R in band | Both |",
       "|---|---:|---:|---:|---:|---:|---:|---:|"]
for L in "BA":
    md.append(f"| Voynich {L} | {voy[L]['gates']['edge']:+.3f} | 100% | {voy[L]['t448']['edge']:+.3f} | {voy[L]['t448']['R']:.3f} | - | - | - |")
for label, L, xs in groups:
    e = med(map(gate("edge"), xs))
    md.append(f"| {label} | {e:+.3f} | {e / voy[L]['gates']['edge']:.1%} | {med(map(trait('edge'), xs)):+.3f} | {med(map(trait('R'), xs)):.3f} | "
              + " | ".join(f"{sum(not set(ks) & set(x['missed']) for x in xs)}/{len(xs)}" for ks in (["edge"], ["R"], ["edge", "R"])) + " |")
md += ["", "### The 12 T448 traits", ""]
fmts = {"edge": "{:+.3f}", "R": "{:.2f}", "reset": "{:.2f}", "wordmi": "{:+.3f}", "near": "{:+.1%}", "oneedit": "{:.1%}",
        "halves": "{:+.3f}", "drift": "{:+.2f}", "types": "{:,.0f}", "MF": "{:+.3f}", "CV": "{:+.3f}", "Rlast": "{:+.3f}"}
md += table([(SC.LABEL[k], trait(k), fmts[k]) for k in T448.KEYS])
md += ["", "### gates.py", ""]
md += table([(h, gate(k), f) for k, h, f in (("edge", "Edge excess", "{:+.3f}"), ("single", "Singletons", "{:.1%}"), ("h1c", "H1 chars", "{:.3f}"),
                                             ("h1g", "H1 glyphs", "{:.3f}"), ("h2c", "h2 chars", "{:.3f}"), ("h2g", "h2 glyphs", "{:.3f}"))])
md += ["", "### Traits missed (of 12), per seed", "", "| Text | Misses, median | Per seed |", "|---|---:|---|"]
for label, _, xs in groups + [("B k 3, hidden seed 521", "B", list(H.values()))]:
    md.append(f"| {label} | {med(len(x['missed']) for x in xs):g} | " + "; ".join(", ".join(x["missed"]) or "none" for x in xs) + " |")
m = RES["medians"]
md += ["", "## Verdict", "",
       f"- Refuted test (B fit edge excess below 60% at every k): k 4 {RES['edge_ratio']['4']:.1%}, k 3 {RES['edge_ratio']['3']:.1%}; not met.",
       *(f"- {L}: Edge MI and R both in band on {m[L]['both']}/5; types {m[L]['types']:,.0f} ({m[L]['types'] / voy[L]['t448']['types'] - 1:+.1%}); "
         f"split share {m[L]['split']:.1%} ({m[L]['split'] / voy[L]['split'] - 1:+.1%}); median misses {m[L]['misses']:g}." for L in "BA"),
       f"- **{RES['verdict']}**: not refuted, and every favored condition on edge and R fails; B types and A split share are out of band.",
       "", "## Reading (exploratory, decides nothing)", "",
       "- Against T565's old chart, the redraw lifts B fit edge excess from 50% to 70% of the Voynich at k 4 and from 44% to 60% at k 3.",
       "- T535's six-table scribe with r2 reaches 98% in B (verdict median +0.244 against +0.250).",
       "- At k 3 three of the five classes call alpha, which holds 45 of the 52 cards, so those calls barely differ from a card draw.",
       "- At k 3 the near-repeat excess is about zero (B -1.2%, A +0.2%), against +29.4% and +24.9% in the Voynich.",
       "- One draw per k. The issue's construction has no counts in it, so other draws of the same rule would give other coupling."]
(out / "t566.md").write_text("\n".join(md) + "\n")
print("\n".join(md))

SCRIBES = [("T535", "6 tables", {L: [T535[f"full|{L}|{s}"] for s in range(610, 615)] for L in "BA"}),
           ("T565", "4, old chart", {L: [T565[f"{L}_k4_seed{s}"] for s in range(800, 805)] for L in "BA"}),
           ("T566", f"{K}, redrawn", {L: [VER[f"{L}_k{K}_seed{s}"] for s in range(810, 815)] for L in "BA"})]
COL = {"B": dg.SERIES[0], "A": dg.SERIES[1]}
svg = dg.Svg(960)
dg.caption(svg, 16, 24, "Redrawing the chart wins back part of the junction coupling, not enough of it",
           "Markers: median of five verdict seeds; small dots: each seed. Dashed: the Voynich, same color as its section.")
dg.legend(svg, 940, 62, [("section B", COL["B"]), ("section A", COL["A"])])
for i, (title, ylab, get, fmt, tick, lim) in enumerate((
        ("Edge MI excess (gates.py)", "excess over shuffled (bits)", gate("edge"), "{:+.3f}", "{:.2f}", (0, .28)),
        ("Split share", "split share (share of tokens)", lambda x: x["split"], "{:.1%}", "{:.0%}", (0, .5)))):
    x, y, w, h = 76 + i * 470, 104, 370, 300
    svg.text(x, y - 14, title, size=12, fill=dg.INK)
    X, Y = dg.axes(svg, x, y, w, h, (.5, 3.5), lim, "scribe (tables on the desk)", ylab, xfmt=lambda v: "", yfmt=tick.format)
    for j, (name, desk, texts) in enumerate(SCRIBES, 1):
        svg.text(X(j), y + h + 15, f"{name}: {desk}", size=11, anchor="middle")
    for L in "BA":
        side = -12 if L == "B" else 12
        v = get(voy[L])
        svg.add(f'<line x1="{x}" y1="{Y(v):.1f}" x2="{x + w}" y2="{Y(v):.1f}" stroke="{COL[L]}" stroke-width="1.5" stroke-dasharray="6 4"/>')
        svg.text(x + 4, Y(v) - 4, f"Voynich {L} {fmt.format(v)}", size=10, fill=dg.INK)
        for j, (name, desk, texts) in enumerate(SCRIBES, 1):
            vals = [get(t) for t in texts[L]]
            for val in vals: svg.add(f'<circle cx="{X(j) + side:.1f}" cy="{Y(val):.1f}" r="2" fill="{dg.INK_SOFT}"/>')
            dg.marker(svg, "circle", X(j) + side, Y(med(vals)), COL[L], f"{name} {L}: {fmt.format(med(vals))}")
            svg.text(X(j) + side + (-9 if L == "B" else 9), Y(med(vals)) + 4, fmt.format(med(vals)), size=10, fill=dg.INK,
                     anchor="end" if L == "B" else "start", tabular=True)
    if i == 0:
        bar = .6 * voy["B"]["gates"]["edge"]
        svg.line(x, Y(bar), x + w, Y(bar), dg.INK_SOFT, 1)
        svg.text(x + 4, Y(bar) - 4, "60% of Voynich B: refuted line", size=10)
        k = med(map(gate("edge"), SCRIBES[2][2]["B"]))
        dg.callout(svg, X(3) - 12, Y(k), f"{k / voy['B']['gates']['edge']:.1%} of Voynich B", dx=-40, dy=-38)
    if i == 0: dg.better_hint(svg, x, y, w, h, "right", label="toward Voynich")
height = dg.footnote(svg, ["scripts/t566_redrawn_chart.py on T535's scribe", "Latin Bible, first 56,000 letters"], dg.host_specs(),
                     ["not a blind design: the lever was chosen after T565"], 460, "github.com/nmoinvaz/voynich-log")
(out / "t566.svg").write_text(svg.finish(height))
