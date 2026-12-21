"""Graph of edge MI against singleton share over the T461 grid. Usage: t461_graph.py RESULTS_DIR"""
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402

out = Path(sys.argv[1]); R = json.load(open(out / "t461.json"))
C = {"tab": dg.SERIES[0], "hom": dg.SERIES[1], "Voynich": dg.SERIES[2], "Timm": dg.SERIES[3], "Naibbe (archive)": dg.SERIES[9]}
svg = dg.Svg(1060)
dg.caption(svg, 60, 24, "Table choice keyed on the last glyph: edge coupling moves, singletons do not",
           "Latin Bible plaintext, edge MI excess within lines. Shaded box: within 25% of Voynich on both measures. Numbers are q.")
lx = 66
for label, color in [("chart: one table per glyph class", C["tab"]), ("chart: best-fitting homophone", C["hom"]), ("Voynich", C["Voynich"]),
                     ("Timm", C["Timm"]), ("Naibbe q = 0", C["Naibbe (archive)"])]:
    svg.add(f'<circle cx="{lx}" cy="58" r="4.5" fill="{color}"/>')
    svg.text(lx + 10, 62, label, size=11, fill=dg.INK)
    lx += dg.text_width(label, 11) + 34
svg.text(1040, 78, "circle: rule carries over line breaks · diamond: fresh card at each new line", size=10, anchor="end")
for i, L in enumerate("AB"):
    x, y, w, h = 60 + i * 480, 110, 400, 360
    X, Y = dg.axes(svg, x, y, w, h, (.30, .75), (.001, 2, "log"), f"singleton share, layout {L}{' (held out)' if L == 'B' else ''}",
                   "edge MI excess (bits, log scale)", xfmt=lambda v: f"{v:.0%}", yfmt=lambda v: f"{v:g}")
    v = R["voynich"][L]
    x0, x1, y0, y1 = X(.75 * v["single"]), X(min(.75, 1.25 * v["single"])), Y(1.25 * v["edge"]), Y(.75 * v["edge"])
    svg.add(f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{x1 - x0:.1f}" height="{y1 - y0:.1f}" fill="{C["Voynich"]}" fill-opacity="0.15"/>')
    for key, r in R["settings"].items():
        nm, lang, lay = key.split("|")
        if lang != "Latin" or lay != L: continue
        chart, q, start = nm.split("_") if nm != "q000" else ("Naibbe (archive)", "q000", "carry")
        if nm == "q000": continue
        px, py = X(r["single"]), Y(r["edge"])
        dg.marker(svg, "circle" if start == "carry" else "diamond", px, py, C[chart], f"{nm}: singletons {r['single']:.1%}, edge MI {r['edge']:+.3f}")
        if start == "fresh": svg.text(px + (-9 if chart == "tab" else 9), py + 3, f"{int(q[1:]) / 100:g}", size=9, anchor="end" if chart == "tab" else "start")
    for nm, r in (("Voynich", v), ("Timm", R["refs"][f"Timm|{L}"]), ("Naibbe (archive)", R["refs"][f"Naibbe (archive)|{L}"])):
        dg.marker(svg, "circle", X(r["single"]), Y(r["edge"]), C[nm], f"{nm}: singletons {r['single']:.1%}, edge MI {r['edge']:+.3f}")
        print(L, nm, f"{r['single']:.1%} {r['edge']:+.3f}")
    b = R["settings"][f"{R['best']}|Latin|{L}"]
    dg.callout(svg, X(b["single"]), Y(b["edge"]), "best on A: table chart, q 0.5, fresh" if L == "A" else "same setting on B", dx=-30, dy=92)
    if L == "B": dg.better_hint(svg, x, y, w, h, "axis", label="closer")
bottom = 530
height = dg.footnote(svg, ["scripts/t461_naibbe_state.py, seed 461", "Greshko Naibbe tables", "Timm generator (archive)"], dg.host_specs(), [], bottom,
                     "github.com/nmoinvaz/voynich-log")
(out / "t461.svg").write_text(svg.finish(height))
