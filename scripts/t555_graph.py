"""Graph of word-pair MI and edge excess on A against k, T510 and T555. Usage: t555_graph.py RESULTS_DIR"""
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402

out = Path(sys.argv[1])
R = json.load(open(out / "t555.json")); old = json.load(open(out.parent / "t510" / "t510.json"))
V = R["voynich"]["A"]
series = [("T510: prefixed words only", list(old["grid"].values()), dg.SERIES[2]),
          ("T555: two-way chart for words starting at the core", list(R["results"]["A"].values()), dg.SERIES[0])]
svg = dg.Svg(760)


def panel(y, key, ylabel):
    x, w, h = 70, 600, 250
    hi = 1.15 * max(V[key] * 1.25, *(p for _, cells, _ in series for c in cells for p in (c[key + "s"] if key + "s" in c else [])))
    X, Y = dg.axes(svg, x, y, w, h, (-.08, 1.08), (0, hi), "probability k of following the chart", ylabel,
                   xfmt=lambda v: f"{v:g}", yfmt=lambda v: f"{v:g}")
    svg.add(f'<rect x="{x}" y="{Y(1.25 * V[key]):.1f}" width="{w}" height="{Y(.75 * V[key]) - Y(1.25 * V[key]):.1f}" fill="{dg.INK_SOFT}" fill-opacity="0.08"/>')
    svg.add(f'<line x1="{x}" y1="{Y(V[key]):.1f}" x2="{x + w}" y2="{Y(V[key]):.1f}" stroke="{dg.INK}"/>')
    svg.text(X(1.07), Y(V[key]) - 5, f"Voynich A {V[key]:+.3f} (band: within 25%)", size=11, anchor="end")
    for i, (name, cells, col) in enumerate(series):
        for a, b in zip(cells, cells[1:]): svg.line(X(a["k"]), Y(a[key]), X(b["k"]), Y(b[key]), col, 2)
        for c in cells:
            for n, p in enumerate(c.get(key + "s", [c[key]])):
                dg.marker(svg, "circle" if i else "diamond", X(c["k"]) + (5 if i else -5), Y(p), col, f"{name}, k {c['k']:g}: {p:+.3f}")
    return X, Y


dg.caption(svg, 70, 24, "Two-way ending and first-glyph chart on Currier A, against T510 (prefixed words only)",
           "Lines: median of seeds 455-459. Diamonds: T510 seeds. Circles: T555 seeds.")
chosen = next(c for c in series[1][1] if c["k"] == R["chosen"])
X, Y = panel(78, "wordmi", "word-pair MI excess (bits)")
dg.callout(svg, X(chosen["k"]), Y(chosen["wordmi"]), f"chosen k = {chosen['k']:g}", dx=-150, dy=-20)
for i, (name, _, col) in enumerate(series):
    dg.marker(svg, "circle" if i else "diamond", 90 + 240 * i, 66, col, name)
    svg.text(102 + 240 * i, 70, name, size=11, fill=dg.INK)
X, Y = panel(400, "edge", "edge excess (bits)")
dg.callout(svg, X(chosen["k"]), Y(chosen["edge"]), f"edge at k = {chosen['k']:g}", dx=-150, dy=30)
print("series k wordmi edge misses")
for name, cells, _ in series:
    for c in cells: print(f"{name[:4]} {c['k']:g} {c['wordmi']:+.3f} {c['edge']:+.3f} {c['misses']}")
height = dg.footnote(svg, ["scripts/t510_suffix_chart.py", "scripts/t555_two_way.py"], dg.host_specs(), [], 400 + 250 + 46,
                     "github.com/nmoinvaz/voynich-log")
(out / "t555.svg").write_text(svg.finish(height))
