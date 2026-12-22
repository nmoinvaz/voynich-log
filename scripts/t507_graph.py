"""Singleton share, types and traits missed against u. Usage: t507_graph.py RESULTSDIR"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as D  # noqa: E402

root = Path(sys.argv[1]) / "t507"
res = json.load(open(root / "t507.json"))
grid = [(0.0, res["off"]["A"]), *((float(u), g) for u, g in res["grid"].items())]
u_best, held = res["chosen"], res["heldout"]
svg = D.Svg(860)
x, w, h = 70, 640, 220
D.caption(svg, 16, 24, "Coining new forms against singleton share, word stock and traits",
          "u is the share of altered rows given a form new to the column. Dot = median of 5 seeds, bar = range.")
for i, (label, shape, color) in enumerate((("A", "circle", D.SERIES[0]), ("B held out", "diamond", D.SERIES[1]))):
    D.marker(svg, shape, x + 6 + 130 * i, 62, color, label); svg.text(x + 16 + 130 * i, 66, label, size=11, fill=D.INK)


def panel(y, key, yrange, ylabel, yfmt, refs):
    X, Y = D.axes(svg, x, y, w, h, (-.03, .85), yrange, "share of alterations that coin a new form, u", ylabel,
                  xfmt=lambda v: f"{v:g}", yfmt=yfmt)
    for value, dash, label in refs:
        svg.add(f'<line x1="{x}" y1="{Y(value):.1f}" x2="{x + w}" y2="{Y(value):.1f}" stroke="{D.INK}" stroke-width="1.5" '
                f'stroke-dasharray="{dash}"/>')
        svg.text(x + w + 6, Y(value) + 4, label, size=11, fill=D.INK)

    def dot(u, v, shape, color, label):
        svg.line(X(u), Y(min(v)), X(u), Y(max(v)), color, 2)
        D.marker(svg, shape, X(u), Y(statistics.median(v)), color, f"{label}, u {u:g}: {statistics.median(v):g}")

    svg.add(f'<polyline points="{" ".join(f"{X(u):.1f},{Y(statistics.median(g[key])):.1f}" for u, g in grid)}" fill="none" '
            f'stroke="{D.SERIES[0]}" stroke-width="2"/>')
    for u, g in grid: dot(u, g[key], "circle", D.SERIES[0], "A")
    dot(u_best + .012, held[key], "diamond", D.SERIES[1], "B held out")
    return X, Y


real = res["singles"]["A"]
X, Y = panel(90, "singles", (.3, .8), "singleton share of types", lambda v: f"{v:.1f}",
             [(real, "6 4", f"Voynich A {real:.3f}"), (.9 * real, "2 3", "10% below")])
v = statistics.median(res["grid"][str(u_best)]["singles"])
D.callout(svg, X(u_best), Y(v), f"chosen u = {u_best}: {v:.3f}", dx=50, dy=70)
real = res["voynich"]["A"]["types"]
X, Y = panel(390, "types", (2000, 7000), "distinct words per 10,000", lambda v: f"{v:,.0f}",
             [(real, "6 4", f"Voynich A {real:,.0f}")])
v = statistics.median(res["grid"][str(u_best)]["types"])
D.callout(svg, X(u_best), Y(v), f"stock swells to {v:,.0f}", dx=-170, dy=-55)
X, Y = panel(690, "seeds", (0, 10), "traits missed (of 12), lower is better", lambda v: f"{v:g}", [(4, "6 4", "bar, 4")])
v = res["grid"][str(u_best)]["median"]
D.callout(svg, X(u_best), Y(v), f"{v:g} missed, over the bar", dx=50, dy=-55)
D.better_hint(svg, x, 690, w, h, "inside", label="fewer", reverse=True)

print("| u | Singletons | Types per 10k | Traits missed |\n|---:|---:|---:|---:|")
for u, g in grid:
    print(f"| {u:g} | {statistics.median(g['singles']):.3f} | {statistics.median(g['types']):,.0f} | {g['median']} |")
height = D.footnote(svg, ["scripts/t507_coined.py, A seeds 455-459, B seeds 460-464"], D.host_specs(), [], 690 + h + 50,
                    repo_url="github.com/nmoinvaz/voynich-log")
(root / "coined_u.svg").write_text(svg.finish(height))
