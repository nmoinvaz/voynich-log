"""Graph of the T485 rate grid. Usage: t485_graph.py RESULTS_DIR"""
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402

out = Path(sys.argv[1]); R = json.load(open(out / "t485.json")); V = R["voynich"]
vs = sorted({float(k.split("|")[1]) for k in R["grid"]})
read_a = [R["grid"][f"A|{v:g}"] for v in vs]
ceil = [R["grid"]["A|0"]] + [R["ceiling"][f"{v:g}"] for v in vs[1:]]
series = [("readable only, A", dg.SERIES[1], "square", read_a),
          ("readable only, B", dg.SERIES[0], "circle", [R["grid"][f"B|{v:g}"] for v in vs]),
          ("any stroke change, A (does not decrypt)", dg.SERIES[9], "diamond", ceil)]
svg = dg.Svg(1160)
dg.caption(svg, 60, 24, "Stroke-count variants: the reader can undo too few of them to make new words",
           "T466's cipher, Latin, seed 461. Solid line: Voynich B; dashed: Voynich A. Shaded: the rule's singleton and h2 limits around Voynich A.")
dg.legend(svg, 1140, 62, [(n, c) for n, c, _, _ in series])
PANELS = [("recovered", "Letters the reader recovers", "plaintext letters (share)", (.5, 1.02), lambda v: f"{v:.0%}"),
          ("single", "Singleton share", "singleton types (share)", (.45, .75), lambda v: f"{v:.0%}"),
          ("h2c", "h2, characters", "h2 (bits)", (1.95, 2.35), lambda v: f"{v:.2f}")]
for i, (k, title, ylab, lim, fmt) in enumerate(PANELS):
    x, y, w, h = 70 + i * 375, 105, 290, 300
    top = max(max(r[k] for r in s[3]) for s in series)
    if k == "recovered": lim = (.5, 1.02)
    elif k == "single": lim = (.45, max(.75, top + .03))
    else: lim = (1.95, max(2.35, top + .03))
    svg.text(x, y - 14, title, size=12, fill=dg.INK)
    X, Y = dg.axes(svg, x, y, w, h, (-.05, 1.05), lim, "rate v of attempting a stroke change", ylab, xfmt=lambda v: f"{v:g}", yfmt=fmt)
    if k != "recovered":
        a = V["A"][k]; lo, hi = (.9 * a, 1.1 * a) if k == "single" else (a - .15, a + .15)
        svg.add(f'<rect x="{x}" y="{Y(min(hi, lim[1])):.1f}" width="{w}" height="{Y(max(lo, lim[0])) - Y(min(hi, lim[1])):.1f}" fill="{dg.SERIES[1]}" fill-opacity="0.10"/>')
        svg.line(x, Y(V["B"][k]), x + w, Y(V["B"][k]), dg.SERIES[0], 1.5)
        svg.add(f'<line x1="{x}" y1="{Y(a):.1f}" x2="{x + w}" y2="{Y(a):.1f}" stroke="{dg.SERIES[1]}" stroke-width="1.5" stroke-dasharray="4 3"/>')
    for name, color, shape, rows in series:
        for v, r in zip(vs, rows):
            dg.marker(svg, shape, X(v), Y(r[k]), color, f"{name}, v {v:g}: {r[k]:.3f}")
    v = R["chosen"]; r = R["grid"][f"A|{v:g}"]
    dg.callout(svg, X(v), Y(r[k]), f"chosen on A: v = {v:g}", dx=30, dy=[50, 66, 66][i])
print("series v recovered single h2c")
for n, _, _, rows in series:
    for v, r in zip(vs, rows): print(f"{n} {v:g} {r['changed']:.1%} {r['single']:.1%} {r['h2c']:.3f}")
height = dg.footnote(svg, ["scripts/t485_inside.py", "Greshko Naibbe tables"], dg.host_specs(), [], 450, "github.com/nmoinvaz/voynich-log")
(out / "t485.svg").write_text(svg.finish(height))
