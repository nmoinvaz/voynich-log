"""Graph of the T489 fusion grid. Usage: t489_graph.py RESULTS_DIR"""
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402

out = Path(sys.argv[1]); R = json.load(open(out / "t489.json"))
C = {"A": dg.SERIES[1], "B": dg.SERIES[0]}; shape = {"A": "square", "B": "circle"}
fs = sorted({float(k.split("|")[1]) for k in R["grid"]})
PANELS = [("single", "Singleton share", "singleton types (share)", (.3, .8)),
          ("split", "One-off words that split into two common words", "split share of one-off types", (0, .55))]
svg = dg.Svg(900)
dg.caption(svg, 60, 24, "Running words together lifts singletons to the Voynich level, but the split share stalls near 22%",
           "Seed 461. Solid line: Voynich B. Dashed: Voynich A. Shaded: the B pass band (singletons ±10%, split share ±25%).")
dg.legend(svg, 880, 62, [("cipher, A layout", C["A"]), ("cipher, B layout", C["B"])])
for i, (k, title, ylab, lim) in enumerate(PANELS):
    x, y, w, h = 70 + i * 440, 105, 340, 300
    svg.text(x, y - 14, title, size=12, fill=dg.INK)
    X, Y = dg.axes(svg, x, y, w, h, (-.01, .19), lim, "fusion rate f", ylab, xfmt=lambda v: f"{v:g}", yfmt=lambda v: f"{v:.0%}")
    t = {L: R["voynich"][L][k] for L in "AB"}; tol = .10 if k == "single" else .25
    svg.add(f'<rect x="{x}" y="{Y(t["B"] * (1 + tol)):.1f}" width="{w}" height="{Y(t["B"] * (1 - tol)) - Y(t["B"] * (1 + tol)):.1f}" fill="{C["B"]}" fill-opacity="0.10"/>')
    svg.line(x, Y(t["B"]), x + w, Y(t["B"]), C["B"], 1.5)
    svg.add(f'<line x1="{x}" y1="{Y(t["A"]):.1f}" x2="{x + w}" y2="{Y(t["A"]):.1f}" stroke="{C["A"]}" stroke-width="1.5" stroke-dasharray="4 3"/>')
    for L in "AB":
        pts = [(X(f), Y(R["grid"][f"{L}|{f:g}"][k])) for f in fs]
        for a, b in zip(pts, pts[1:]): svg.line(*a, *b, C[L], 1)
        for f, p in zip(fs, pts): dg.marker(svg, shape[L], *p, C[L], f"{L}, f {f:g}: {R['grid'][f'{L}|{f:g}'][k]:.1%}")
    f = R["best"]
    dg.callout(svg, X(f), Y(R["grid"][f"B|{f:g}"][k]), f"B at f = {f:g}, chosen on A", dx=34, dy=[52, 98][i])
print("layout f single split h2c")
for key, v in R["grid"].items(): print(key.replace("|", " "), f"{v['single']:.1%} {v['split']:.1%} {v['h2c']:.3f}")
height = dg.footnote(svg, ["scripts/t489_fusion.py", "Greshko Naibbe tables", "Latin Bible, first 56,000 letters"], dg.host_specs(),
                     ["character h2 on B is outside the band at every f"], 450, "github.com/nmoinvaz/voynich-log")
(out / "t489.svg").write_text(svg.finish(height))
