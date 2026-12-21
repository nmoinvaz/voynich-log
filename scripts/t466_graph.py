"""Graph of edge MI against singleton share over the T466 grid. Usage: t466_graph.py RESULTS_DIR"""
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402

out = Path(sys.argv[1]); R = json.load(open(out / "t466.json")); BA = json.load(open(out / "b_all.json"))
old = json.load(open(out.parent / "t461/t461.json"))
ms = {"m000": ("m = 0", dg.SERIES[9]), "m025": ("m = 0.25", dg.SERIES[0]), "m050": ("m = 0.5", dg.SERIES[1]), "m100": ("m = 1", dg.SERIES[3])}
shapes = dict(zip(["q050", "q080", "q100"], dg.SHAPES))
refs = {"Voynich": dg.SERIES[2], "Timm": dg.SERIES[4], "Naibbe (archive)": dg.SERIES[5], "T461 best (fitted chart)": dg.SERIES[6]}
svg = dg.Svg(1060)
dg.caption(svg, 60, 24, "Unfitted charts and a final-glyph modifier: coupling appears, singletons stay short",
           "Latin Bible plaintext, edge MI excess within lines. Shaded box: within 25% of Voynich on both measures. Shape is q.")
lx = 66
for y, items in ((58, [(f"modifier {a}", c, "circle") for a, c in ms.values()] + [(f"q = {int(q[1:]) / 100:g}", dg.INK, s) for q, s in shapes.items()]),
                 (78, [(k, c, "circle") for k, c in refs.items()])):
    lx = 66
    for label, color, shape in items:
        dg.marker(svg, shape, lx, y, color, label)
        svg.text(lx + 10, y + 4, label, size=11, fill=dg.INK)
        lx += dg.text_width(label, 11) + 34
for i, L in enumerate("AB"):
    x, y, w, h = 60 + i * 480, 130, 400, 360
    X, Y = dg.axes(svg, x, y, w, h, (.35, .75), (.04, .8, "log"), f"singleton share, layout {L}{' (held out)' if L == 'B' else ' (selection)'}",
                   "edge MI excess (bits, log scale)", xfmt=lambda v: f"{v:.0%}", yfmt=lambda v: f"{v:g}")
    v = R["voynich"][L]
    x0, x1, y0, y1 = X(.75 * v["single"]), X(min(.75, 1.25 * v["single"])), Y(1.25 * v["edge"]), Y(.75 * v["edge"])
    svg.add(f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{x1 - x0:.1f}" height="{y1 - y0:.1f}" fill="{refs["Voynich"]}" fill-opacity="0.15"/>')
    for nm, r in (R["A"] if L == "A" else BA).items():
        c, q, m = nm.split("_")
        dg.marker(svg, shapes[q], X(r["single"]), Y(r["edge"]), ms[m][1], f"{nm}: singletons {r['single']:.1%}, edge MI {r['edge']:+.3f}")
    for nm, r in (("Voynich", v), ("Timm", old["refs"][f"Timm|{L}"]), ("Naibbe (archive)", old["refs"][f"Naibbe (archive)|{L}"]),
                  ("T461 best (fitted chart)", old["settings"][f"{old['best']}|Latin|{L}"])):
        if r["edge"] >= .04:
            dg.marker(svg, "circle", X(r["single"]), Y(r["edge"]), refs[nm], f"{nm}: singletons {r['single']:.1%}, edge MI {r['edge']:+.3f}")
        print(L, nm, f"{r['single']:.1%} {r['edge']:+.3f}")
    b = (R["A"] if L == "A" else BA)[R["best"]]
    dg.callout(svg, X(b["single"]), Y(b["edge"]), "chosen on A: r2, q 0.5, m 0.25" if L == "A" else "chosen setting on B", dx=30, dy=88)
    svg.text(x + 8, y + h - 10, f"Timm ({old['refs'][f'Timm|{L}']['edge']:+.3f}) and archive Naibbe ({old['refs'][f'Naibbe (archive)|{L}']['edge']:+.3f}) are below the axis",
             size=10)
    if L == "B": dg.better_hint(svg, x, y, w, h, "axis", label="closer")
height = dg.footnote(svg, ["scripts/t466_unfitted.py, seed 461", "Greshko Naibbe tables", "B panel beyond the chosen setting: exploratory"], dg.host_specs(), [], 550,
                     "github.com/nmoinvaz/voynich-log")
(out / "t466.svg").write_text(svg.finish(height))
