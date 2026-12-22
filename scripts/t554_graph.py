"""T554 sheet map: partner-leaf excess against nesting slope; prints the plotted numbers. Usage: t554_graph.py OUT.svg"""
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_graphs import INK, INK_SOFT, SERIES, Svg, axes, better_arrow, caption, callout, dodge_markers, footnote, host_specs, legend, marker  # noqa: E402

rd = Path(__file__).resolve().parent.parent / "results"
res = json.loads((rd / "t554/t554.json").read_text())
VCI = (-16.59, -7.72)
T303 = [("T303 nesting order", "nesting order", "square", SERIES[1]), ("T303 loose sheets", "sheets as units, shuffled", "cross", SERIES[2]),
        ("T303 binding order", "binding order", "triangle-down", SERIES[-1])]
OURS = [("T535: per quire, binding order", "t535", "triangle", SERIES[3]), ("per quire, shuffled stack", "stack", "circle", SERIES[4]),
        ("T554: per sheet, shuffled stack", "sheet", "circle", SERIES[6])]
pts = []
for name, order, shape, color in T303:
    rows = [[x.strip() for x in ln.strip("|").split("|")] for ln in (rd / "t303.md").read_text().splitlines()]
    pts.append((name, shape, color, {r[2]: (float(r[3]), float(r[4])) for r in rows if len(r) == 5 and r[0] == "Scribe" and r[1] == order}))
for name, arm, shape, color in OURS:
    pts.append((name, shape, color, {k.split("|")[1]: (x["partner"], x["slope"]) for k, x in res["books"].items() if k.split("|")[0] == arm}))
voy = (res["voynich sheet"]["partner"], res["voynich sheet"]["slope"])

print("| Text | Seed | Partner-leaf excess | Nesting slope |\n|---|---:|---:|---:|")
print(f"| Voynich | - | {voy[0]:+.2f} | {voy[1]:+.3f} |")
for name, _, _, d in pts:
    for s, (x, y) in d.items(): print(f"| {name} | {s} | {x:+.2f} | {y:+.3f} |")

xs = [x for *_, d in pts for x, _ in d.values()] + list(VCI)
ys = [y for *_, d in pts for _, y in d.values()] + [voy[1]]
xr, yr = (min(-26, min(xs) - 2), max(6, max(xs) + 2)), (min(-8, min(ys) - 1), max(14, max(ys) + 1))
svg = Svg(900)
top = caption(svg, 16, 22, "Which scribe lands where the Voynich does on the sheet map",
              "Left: a bifolio's two leaves alike beyond their binding distance. Up: neighboring sheets alike. One marker per seed.")
items = [(n, c) for n, _, c, _ in pts]
for i, (name, shape, color, _) in enumerate(pts):
    x, y = 24 + 290 * (i % 3), top + 12 + 18 * (i // 3)
    marker(svg, shape, x, y - 4, color, name); svg.text(x + 12, y, name, size=11, fill=INK)
x0, y0, pw, ph = 90, top + 56, 690, 420
sign = lambda v: f"{v:+.0f}" if v else "0"
xm, ym = axes(svg, x0, y0, pw, ph, xr, yr, "partner-leaf excess over binding-distance prediction (d2 x 1000)",
              "nesting slope (d2 x 1000 per sheet)", xfmt=sign, yfmt=sign)
svg.line(xm(0), y0, xm(0), y0 + ph, INK_SOFT); svg.line(x0, ym(0), x0 + pw, ym(0), INK_SOFT)
svg.line(xm(VCI[0]), ym(voy[1]), xm(VCI[1]), ym(voy[1]), SERIES[0], 2)
for e in VCI: svg.line(xm(e), ym(voy[1]) - 6, xm(e), ym(voy[1]) + 6, SERIES[0], 2)
place = {i: {s: (xm(x), ym(y)) for s, (x, y) in d.items()} for i, (*_, d) in enumerate(pts)}
for i, sp in dodge_markers(place).items():
    name, shape, color, d = pts[i]
    for s, (px, py) in sp.items():
        marker(svg, shape, px, py, color, f"{name}, seed {s}: partner excess {d[s][0]:+.1f}, nesting slope {d[s][1]:+.2f}")
marker(svg, "diamond", xm(voy[0]), ym(voy[1]), SERIES[0], f"Voynich: partner excess {voy[0]:+.1f}, nesting slope {voy[1]:+.2f}")
callout(svg, xm(voy[0]), ym(voy[1]), f"Voynich {voy[0]:+.1f}, {voy[1]:+.1f} (bar: 95% interval)", dx=30, dy=-130)
better_arrow(svg, x0 + 170, y0 + ph - 18, x0 + 40, y0 + ph - 18, label="partners alike")
height = footnote(svg, ["Voynich: ZL3b-n.txt", "t303_sheet_map.py (seeds 21-25)", "t535_combined_edge.py (610-614)",
                        "t554_sheet_revisions.py (740-744)"], host_specs(), [], y0 + ph + 50)
out = Path(sys.argv[1]); out.write_text(svg.finish(height)); print(out)
