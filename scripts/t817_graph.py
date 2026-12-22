"""T817: T806's tie with ZL's doubtful spaces dropped or joined."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

results = Path(__file__).resolve().parents[1] / "results"
score, gate = (json.loads((results / f"t817/{n}.json").read_text()) for n in ("score", "gate"))
before = json.loads((results / "t806/score.json").read_text())["B"]["ZL"]
certain = score["certain spaces"]
series = [
    ("ZL, all pairs (T806)", g.SERIES[1], "square", before),
    ("ZL, certain spaces only", g.SERIES[0], "circle", certain),
    ("ZL, doubtful spaces joined", g.SERIES[2], "triangle", score["doubtful spaces joined"]),
    ("IT2a, all pairs", g.SERIES[3], "diamond", score["IT2a, all pairs"]),
    ("planted split words, a quarter unmarked", g.SERIES[-1], "circle",
     gate["arms"]["split, a quarter unmarked"]["mean"]),
]

svg = g.Svg(760)
svg.text(18, 26, "The length tie between touching B words survives without doubtful spaces", 17, g.INK,
         weight="bold")
svg.text(18, 48, "Lengths against the page mean and the same position in the line. 0 is words exchanged "
                 "within page and first glyph.")
svg.text(18, 66, "Certain spaces only drops the 916 touching pairs (7%) that ZL separates with a doubtful "
                 "space.")
left, top, width, height = 80, 128, 640, 300
xmap, ymap = g.axes(svg, left, top, width, height, (.7, 3.3), (-.02, .12), "words apart on the line",
                    "correlation of length (higher is more alike)",
                    xfmt=lambda v: str(int(v)) if v == int(v) else "", yfmt=lambda v: f"{v:.2f}")
svg.line(left, ymap(0), left + width, ymap(0), g.INK_SOFT)
svg.add(f'<line x1="{xmap(.75):.1f}" y1="{ymap(.0475):.1f}" x2="{xmap(1.35):.1f}" y2="{ymap(.0475):.1f}" '
        f'stroke="{g.INK_SOFT}" stroke-width="1.5" stroke-dasharray="3 3"/>')
svg.text(xmap(.75), ymap(.0475) + 16, "floor for a call, +.0475")
points = {i: {k: (xmap(k), ymap(v[f"E{k}"])) for k in (1, 2, 3)} for i, (_, _, _, v) in enumerate(series)}
spread = g.dodge_markers(points, step=12.0, tol=9.0)
for i, (name, color, shape, v) in enumerate(series):
    path = " ".join(f"{x:.1f},{y:.1f}" for x, y in points[i].values())
    dash = ' stroke-dasharray="5 4"' if name.startswith("planted") else ""
    svg.add(f'<polyline points="{path}" fill="none" stroke="{color}" stroke-width="2"{dash}/>')
for i, (name, color, shape, v) in enumerate(series):
    for k, (x, y) in spread[i].items():
        g.marker(svg, shape, x, y, color, f"{name}, {k} apart: {v[f'E{k}']:+.3f}")
x, y = spread[1][1]
g.callout(svg, x, y, f"certain spaces only {certain['E1']:+.3f}, p = .001", 60, -20)
g.better_hint(svg, left, top, width, height, "inside", label="more alike")
g.legend(svg, left + width, 92, [(name, color) for name, color, _, _ in series[:3]])
g.legend(svg, left + width, 110, [(name, color) for name, color, _, _ in series[3:]])
bottom = g.footnote(svg, ["ZL3b-n, IT2a-n, Currier B (planted line: ZL, exchanged words)",
                          "t817_spaces.py · Random(817); T806: t806_tie.py · Random(806)"],
                    g.host_specs(), ["A split that ZL marked as a certain space is invisible to this test."],
                    top + height + 40, "https://github.com/nmoinvaz/voynich-log")
(results / "t817/t817.svg").write_text(svg.finish(bottom))
print("| Series | 1 apart | 2 apart | 3 apart |\n|---|---:|---:|---:|")
for name, _, _, v in series:
    print(f"| {name} | {v['E1']:+.3f} | {v['E2']:+.3f} | {v['E3']:+.3f} |")
