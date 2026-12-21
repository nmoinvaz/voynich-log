"""Graph of the T484 q grid. Usage: t484_graph.py RESULTS_DIR"""
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402

out = Path(sys.argv[1]); R = json.load(open(out / "t484.json"))
C = {"A": dg.SERIES[1], "B": dg.SERIES[0]}; shape = {"A": "square", "B": "circle"}
qs = sorted({float(k.split("|")[1]) for k in R["grid"]})
PANELS = [("edge", "Edge MI excess", "edge MI excess (bits)", (0, .65), lambda v: f"{v:.2f}", lambda t: (.75 * t, 1.25 * t)),
          ("single", "Singleton share", "singleton types (share)", (.4, .75), lambda v: f"{v:.0%}", lambda t: (.75 * t, min(.75, 1.25 * t))),
          ("h2c", "h2, characters", "h2 (bits)", (1.8, 2.35), lambda v: f"{v:.2f}", lambda t: (t - .15, t + .15))]
svg = dg.Svg(1160)
dg.caption(svg, 60, 24, "Following the chart more strictly doubles the coupling and leaves B's singletons where they were",
           "Chart r2, final-glyph change .25, Latin, seed 461. Shaded: the gate around Voynich B (the line is Voynich B). Voynich A dashed.")
dg.legend(svg, 1140, 62, [("cipher, A layout", C["A"]), ("cipher, B layout", C["B"])])
for i, (k, title, ylab, lim, fmt, gate) in enumerate(PANELS):
    x, y, w, h = 70 + i * 375, 105, 290, 300
    svg.text(x, y - 14, title, size=12, fill=dg.INK)
    X, Y = dg.axes(svg, x, y, w, h, (.47, 1.03), lim, "probability q of following the chart", ylab, xfmt=lambda v: f"{v:g}", yfmt=fmt)
    t = {L: R["voynich"][L][k] for L in "AB"}; lo, hi = gate(t["B"])
    svg.add(f'<rect x="{x}" y="{Y(hi):.1f}" width="{w}" height="{Y(lo) - Y(hi):.1f}" fill="{C["B"]}" fill-opacity="0.10"/>')
    svg.line(x, Y(t["B"]), x + w, Y(t["B"]), C["B"], 1.5)
    svg.add(f'<line x1="{x}" y1="{Y(t["A"]):.1f}" x2="{x + w}" y2="{Y(t["A"]):.1f}" stroke="{C["A"]}" stroke-width="1.5" stroke-dasharray="4 3"/>')
    for L in "AB":
        for q in qs:
            v = R["grid"][f"{L}|{q:.2f}"][k]
            dg.marker(svg, shape[L], X(q), Y(v), C[L], f"{L}, q {q:g}: {v:.3f}")
    q = R["fit"]["B"]
    dg.callout(svg, X(q), Y(R["grid"][f"B|{q:.2f}"][k]), f"B: q = {q:g}", dx=[40, 20, 20][i], dy=[34, 52, -62][i])
    if k == "edge": dg.callout(svg, X(.5), Y(R["grid"]["A|0.50"][k]), "A: q = 0.5", dx=14, dy=-90)
print("layout q edge single h2c")
for k, v in R["grid"].items(): print(k.replace("|", " "), f"{v['edge']:+.3f} {v['single']:.1%} {v['h2c']:.3f}")
height = dg.footnote(svg, ["scripts/t484_b_follow.py", "Greshko Naibbe tables"], dg.host_specs(), ["h2 gate missed by .004 bit at q .7 (median of 5 seeds)"], 450,
                     "github.com/nmoinvaz/voynich-log")
(out / "t484.svg").write_text(svg.finish(height))
