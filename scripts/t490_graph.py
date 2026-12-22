"""Graph of the T490 deck grid on layout B. Usage: t490_graph.py RESULTS_DIR"""
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402

out = Path(sys.argv[1]); R = json.load(open(out / "t490.json"))
ORD = [("fixed", "fixed order", dg.SERIES[0], "circle"), ("rand1", "random order 1", dg.SERIES[1], "square"),
       ("rand2", "random order 2", dg.SERIES[2], dg.SHAPES[2]), ("rand3", "random order 3", dg.SERIES[3], dg.SHAPES[3])]
v = R["voynich"]["B"]
PANELS = [("single", "Singleton types: no deck in the h2 band reaches the gate", "singleton types (share)", (.40, .72)),
          ("cover", "Tokens in types used 5+ times: a concentrated deck overshoots", "tokens in types used 5+ times (share)", (.62, .92))]
svg = dg.Svg(900)
dg.caption(svg, 60, 24, "An uneven B deck brings h2 to the Voynich's, but singleton types fall further",
           "Seed 461, one point per deck (s from 0 to 3). Line: Voynich B. Shaded: the h2 band (.15 bit) and, left, the singleton gate (25%).")
dg.legend(svg, 880, 62, [(label, c) for _, label, c, _ in ORD])
for i, (k, title, ylab, lim) in enumerate(PANELS):
    x, y, w, h = 70 + i * 440, 105, 340, 300
    svg.text(x, y - 14, title, size=11, fill=dg.INK)
    X, Y = dg.axes(svg, x, y, w, h, (1.82, 2.23), lim, "h2 in characters (bits)", ylab, xfmt=lambda a: f"{a:.2f}", yfmt=lambda a: f"{a:.0%}")
    svg.add(f'<rect x="{X(v["h2c"] - .15):.1f}" y="{y}" width="{X(v["h2c"] + .15) - X(v["h2c"] - .15):.1f}" height="{h}" fill="{dg.SERIES[0]}" fill-opacity="0.07"/>')
    svg.line(X(v["h2c"]), y, X(v["h2c"]), y + h, dg.INK_SOFT, 1)
    if k == "single":
        svg.add(f'<rect x="{x}" y="{y}" width="{w}" height="{Y(v[k] * .75) - y:.1f}" fill="{dg.SERIES[1]}" fill-opacity="0.07"/>')
    svg.line(x, Y(v[k]), x + w, Y(v[k]), dg.INK_SOFT, 1)
    for o, label, c, shape in ORD:
        for key, r in R["grid"].items():
            L, order, s = key.split("|")
            if L == "B" and (order == o or (s == "0")):
                if s == "0" and o != "fixed": continue
                dg.marker(svg, shape, X(r["h2c"]), Y(r[k]), c, f"{order}, s {s}: h2 {r['h2c']:.3f}, {r[k]:.1%}")
    a, b = R["grid"]["B|fixed|0"], R["grid"]["B|%s|%s" % tuple(R["fit"]["B"])]
    dg.callout(svg, X(a["h2c"]), Y(a[k]), "T484 deck (s = 0)", dx=-30, dy=[-70, 60][i])
    dg.callout(svg, X(b["h2c"]), Y(b[k]), "fitted deck", dx=[-40, -60][i], dy=[-40, -40][i])
    dg.marker(svg, "diamond" if "diamond" in dg.SHAPES else dg.SHAPES[-1], X(v["h2c"]), Y(v[k]), dg.INK, f"Voynich B: h2 {v['h2c']:.3f}, {v[k]:.1%}")
print("layout order s h2c single cover")
for key, r in R["grid"].items(): print(key.replace("|", " "), f"{r['h2c']:.3f} {r['single']:.1%} {r['cover']:.1%}")
height = dg.footnote(svg, ["scripts/t490_table_mix.py", "Greshko Naibbe tables", "Latin Bible, first 56,000 letters"], dg.host_specs(),
                     ["both gates sit near their limits at s = 0"], 450, "github.com/nmoinvaz/voynich-log")
(out / "t490.svg").write_text(svg.finish(height))
