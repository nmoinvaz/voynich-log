"""Graph of the T510 chart from suffix part to core part. Usage: t510_graph.py RESULTS_DIR"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402

out = Path(sys.argv[1]); R = json.load(open(out / "t510.json"))
G, V, best = R["grid"], R["voynich"], R["chosen"]
for L in "AB": V[L]["edge"] = R["voynich_edge"][L]
B = {0: json.load(open(out.parent / "t501" / "t501.json"))["results"]["B"]["traits"], best: R["results"]["B"]["traits"]}
svg = dg.Svg(760)
dg.caption(svg, 70, 24, "The ending-to-core chart keeps edge coupling in range but misses the word-pair information",
           "Sheet walk, s .05, chart r4. Line: median on A. Points: seeds 455-459. Bands: within 25% of Voynich.")

edges = {0: json.load(open(out.parent / "t501" / "t501.json"))["results"]["B"]["edges"], best: R["results"]["B"]["edges"]}


def panel(y, key, scale, ylim, ylabel, fmt):
    x, w, h = 70, 600, 250
    X, Y = dg.axes(svg, x, y, w, h, (-.08, 1.12), ylim, "probability k of following the core chart", ylabel,
                   xfmt=lambda v: f"{v:g}", yfmt=lambda v: f"{v:g}")
    for L, col, dash in (("A", dg.INK_SOFT, ""), ("B", dg.INK, ' stroke-dasharray="5 3"')):
        v = scale * V[L][key]
        svg.add(f'<rect x="{x}" y="{Y(1.25 * v):.1f}" width="{w}" height="{Y(.75 * v) - Y(1.25 * v):.1f}" fill="{dg.INK_SOFT}" fill-opacity="0.08"/>')
        svg.add(f'<line x1="{x}" y1="{Y(v):.1f}" x2="{x + w}" y2="{Y(v):.1f}" stroke="{col}"{dash}/>')
        svg.text(X(.375), Y(v) - 5, f"Voynich {L} {fmt(v)}", size=11, anchor="middle")
    cells = list(G.values())
    for a, b in zip(cells, cells[1:]): svg.line(X(a["k"]), Y(scale * a[key]), X(b["k"]), Y(scale * b[key]), dg.SERIES[0], 2)
    for c in cells:
        for i, p in enumerate(c[key + "s"]):
            dg.marker(svg, "circle", X(c["k"]), Y(scale * p), dg.SERIES[0], f"A, k {c['k']:g}, seed {455 + i}: {fmt(scale * p)}")
    for k in B:
        for i, t in enumerate(edges[k] if key == "edge" else [t[key] for t in B[k]]):
            dg.marker(svg, "diamond", X(k) + 14, Y(scale * t), dg.SERIES[2], f"B, k {k:g}, seed {455 + i}: {fmt(scale * t)}")
    return X, Y


X, Y = panel(70, "wordmi", 1, (0, .13), "word-pair MI excess (bits)", lambda v: f"{v:+.3f}")
dg.callout(svg, X(1), Y(G["k100"]["wordmi"]), "k = 1: short on A", dx=-150, dy=-20)
dg.callout(svg, X(1) + 14, Y(statistics.median(t["wordmi"] for t in B[1])), "held-out B overshoots", dx=-175, dy=-8)
svg.text(X(.02), Y(.04), "circles: A; diamonds: held-out B at k = 0 and 1", size=11, fill=dg.INK)
panel(390, "edge", 1, (0, .34), "edge excess (bits)", lambda v: f"{v:+.3f}")
print("k wordmi-A edge-A misses")
for c in G.values(): print(f"{c['k']:g} {c['wordmi']:+.3f} {c['edge']:+.3f} {c['misses']}")
for k in B: print(f"B {k:g} {statistics.median(t['wordmi'] for t in B[k]):+.3f}")
height = dg.footnote(svg, ["scripts/t510_suffix_chart.py"], dg.host_specs(), [], 390 + 250 + 46, "github.com/nmoinvaz/voynich-log")
(out / "t510.svg").write_text(svg.finish(height))
