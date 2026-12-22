"""Graph of the T501 finger rules. Usage: t501_graph.py RESULTS_DIR"""
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402

out = Path(sys.argv[1]); R = json.load(open(out / "t501.json"))
G, V, best = R["grid"], R["voynich_near"], R["chosen"]
svg = dg.Svg(760)
dg.caption(svg, 70, 24, "Near-repeats come from the finger keeping its row; at s .05 they match Voynich",
           "Sheet walk, chart r4, seeds 455-459. Lines: median on A. Points: seeds. Bands: within 25% of Voynich.")
x, y, w, h = 70, 70, 600, 340
X, Y = dg.axes(svg, x, y, w, h, (-.01, .21), (-20, 150), "probability s that a finger is not placed anew",
               "near-repeat excess (%)", xfmt=lambda v: f"{v:g}", yfmt=lambda v: f"{v:g}")
for L, col, dash in (("A", dg.INK_SOFT, ""), ("B", dg.INK, ' stroke-dasharray="5 3"')):
    v = 100 * V[L]
    svg.add(f'<rect x="{x}" y="{Y(1.25 * v):.1f}" width="{w}" height="{Y(.75 * v) - Y(1.25 * v):.1f}" fill="{dg.INK_SOFT}" fill-opacity="0.08"/>')
    svg.add(f'<line x1="{x}" y1="{Y(v):.1f}" x2="{x + w}" y2="{Y(v):.1f}" stroke="{col}"{dash}/>')
    svg.text(x + w - 6, Y(v) + (14 if L == "A" else -6), f"Voynich {L} {v:+.1f}%", size=11, anchor="end")
rules = (("indep", "stays on its row (T500's rule)", dg.SERIES[0], "circle", (0, .05, .1, .2)),
         ("skip", "slips down one row instead", dg.SERIES[1], "square", (0, .1, .2)))
for rule, label, col, shape, ss in rules:
    def cell(s): return G[f"{'indep' if s == 0 else rule}_s{round(s * 100):02d}"]
    for a, b in zip(ss, ss[1:]): svg.line(X(a), Y(100 * cell(a)["near"]), X(b), Y(100 * cell(b)["near"]), col, 2)
    for s in ss:
        if s == 0 and rule == "skip": continue
        for i, p in enumerate(cell(s)["nears"]):
            dg.marker(svg, shape, X(s), Y(100 * p), col, f"{rule} s {s:g}, A seed {455 + i}: {p:+.1%}, {cell(s)['seeds'][i]} missed")
for i, p in enumerate(R["results"]["B"]["nears"]):
    dg.marker(svg, "diamond", X(best["s"]) + 14, Y(100 * p), dg.SERIES[2], f"held-out B, seed {455 + i}: {p:+.1%}")
chosen = 100 * R["results"]["A"]["near"]
dg.callout(svg, X(best["s"]), Y(chosen), f"chosen on A: s = {best['s']:g}", dx=-20, dy=-90)
svg.text(X(.15) - 10, Y(94), "A: finger stays on its row (T500's rule)", size=11, fill=dg.INK, anchor="end")
svg.text(X(.15) + 10, Y(58), "A: finger slips down one row instead", size=11, fill=dg.INK)
svg.text(X(best["s"]) + 24, Y(2), "diamonds: held-out B at the chosen setting", size=11, fill=dg.INK)
print("rule near-A(%) misses")
for k, c in G.items(): print(f"{k} {100 * c['near']:+.1f} {c['misses']}")
height = dg.footnote(svg, ["scripts/t501_finger.py"], dg.host_specs(), [], y + h + 46, "github.com/nmoinvaz/voynich-log")
(out / "t501.svg").write_text(svg.finish(height))
