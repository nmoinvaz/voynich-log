"""Singleton share and types against the slip rate v. Usage: t514_graph.py RESULTSDIR"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as D  # noqa: E402

root = Path(sys.argv[1]) / "t514"
res, extra = json.load(open(root / "t514.json")), json.load(open(root / "beyond.json"))
grid = [(0.0, res["off"]["A"]), *((float(v), g) for v, g in res["grid"].items())]
past = [grid[-1], *((float(v), extra[v]) for v in ("0.25", "0.3"))]
held = [(0.0, res["heldout_off"]), (res["chosen"], res["heldout"])]
svg = D.Svg(860)
x, w, h = 70, 620, 230
med = statistics.median
D.caption(svg, 16, 24, "Pen slips add too few once-only words",
          "v is the share of words with one glyph slipped. Dot = median of 5 seeds, bar = range. Dotted blue line, gray dots: past the grid.")
for i, (label, shape, color) in enumerate((("A", "circle", D.SERIES[0]), ("B held out", "diamond", D.SERIES[1]))):
    D.marker(svg, shape, x + 6 + 130 * i, 62, color, label); svg.text(x + 16 + 130 * i, 66, label, size=11, fill=D.INK)


def panel(y, key, yrange, ylabel, yfmt, refs):
    X, Y = D.axes(svg, x, y, w, h, (-.015, .32), yrange, "share of words with a slip, v", ylabel,
                  xfmt=lambda v: f"{v:g}", yfmt=yfmt)
    for value, dash, label in refs:
        svg.add(f'<line x1="{x}" y1="{Y(value):.1f}" x2="{x + w}" y2="{Y(value):.1f}" stroke="{D.INK}" stroke-width="1.5" '
                f'stroke-dasharray="{dash}"/>')
        svg.text(x + w + 6, Y(value) + 4, label, size=11, fill=D.INK)

    def line(points, color, dash=""):
        svg.add(f'<polyline points="{" ".join(f"{X(v):.1f},{Y(med(g[key])):.1f}" for v, g in points)}" fill="none" '
                f'stroke="{color}" stroke-width="2"{dash}/>')

    def dots(points, shape, color, label):
        for v, g in points:
            svg.line(X(v), Y(min(g[key])), X(v), Y(max(g[key])), color, 2)
            D.marker(svg, shape, X(v), Y(med(g[key])), color, f"{label}, v {v:g}: {med(g[key]):,.3f}")

    line(grid, D.SERIES[0]); line(past, D.SERIES[0], ' stroke-dasharray="3 4"'); line(held, D.SERIES[1])
    dots(grid, "circle", D.SERIES[0], "A"); dots(past[1:], "circle", D.SERIES[-1], "A, past the grid (exploratory)")
    dots(held, "diamond", D.SERIES[1], "B held out")
    return X, Y


real = res["singles"]
X, Y = panel(90, "singles", (.3, .75), "singleton share of types", lambda v: f"{v:.1f}",
             [(real["A"], "6 4", f"Voynich A {real['A']:.3f}"), (.9 * real["A"], "2 3", "A, 10% below")])
v = med(res["grid"]["0.2"]["singles"])
D.callout(svg, X(.2), Y(v), f"grid top: {v:.3f}, short of the 10% line", dx=-60, dy=-75)
real = res["voynich"]
X, Y = panel(400, "types", (2200, 3900), "distinct words per 10,000 (types)", lambda v: f"{v:,.0f}",
             [(real["A"]["types"], "6 4", f"Voynich A {real['A']['types']:,.0f}"),
              (1.25 * real["A"]["types"], "2 3", "A, 25% above"),
              (real["B"]["types"], "1 5", f"Voynich B {real['B']['types']:,.0f}")])
v = med(res["heldout"]["types"])
D.callout(svg, X(.2), Y(v), f"B: {v / real['B']['types'] - 1:+.0%} types", dx=40, dy=70)

print("| Layout | v | Singletons | Types per 10k |\n|---|---:|---:|---:|")
for L, points in (("A", grid + past[1:]), ("B", held)):
    for u, g in points: print(f"| {L} | {u:g} | {med(g['singles']):.3f} | {med(g['types']):,.0f} |")
height = D.footnote(svg, ["scripts/t514_pen_slips.py, A seeds 455-459, B seeds 460-464; past the grid: t514_beyond.py"],
                    D.host_specs(), [], 400 + h + 50, repo_url="github.com/nmoinvaz/voynich-log")
(root / "slips_v.svg").write_text(svg.finish(height))
