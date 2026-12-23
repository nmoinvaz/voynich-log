"""T806: how alike in length two words are, by how far apart they stand."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t1106/replay"
score, gate = (json.loads((out / f"{n}.json").read_text()) for n in ("score", "gate"))
series = [
    ("ZL, real", g.SERIES[0], "circle", score["B"]["ZL"]),
    ("IT2a, real", g.SERIES[1], "square", score["B"]["IT"]),
    ("planted: 6% of words cut in two", g.SERIES[2], "triangle", gate["ZL"]["arms"]["split"]["mean"]),
    ("planted: length drifting over 10 words", g.SERIES[-1], "diamond", gate["ZL"]["arms"]["drift"]["mean"]),
]

svg = g.Svg(760)
svg.text(18, 26, "Touching words in B are alike in length, words further apart are not", 17, g.INK, weight="bold")
svg.text(18, 48, "Lengths against the page mean and the same position in the line. 0 is words exchanged "
                 "within page and first glyph.")
svg.text(18, 66, "A drift would hold up at 2 and 3 words apart. Words cut in two would make the same "
                 "shape as the real text.")
left, top, width, height = 80, 110, 640, 300
xmap, ymap = g.axes(svg, left, top, width, height, (.7, 3.3), (-.02, .12), "words apart on the line",
                    "correlation of length (higher is more alike)",
                    xfmt=lambda v: str(int(v)) if v == int(v) else "", yfmt=lambda v: f"{v:.2f}")
svg.line(left, ymap(0), left + width, ymap(0), g.INK_SOFT)
points = {i: {k: (xmap(k), ymap(v[f"E{k}"])) for k in (1, 2, 3)} for i, (_, _, _, v) in enumerate(series)}
spread = g.dodge_markers(points, step=12.0, tol=9.0)
for i, (name, color, shape, v) in enumerate(series):
    path = " ".join(f"{x:.1f},{y:.1f}" for x, y in points[i].values())
    dash = ' stroke-dasharray="5 4"' if name.startswith("planted") else ""
    svg.add(f'<polyline points="{path}" fill="none" stroke="{color}" stroke-width="2"{dash}/>')
for i, (name, color, shape, v) in enumerate(series):
    for k, (x, y) in spread[i].items():
        g.marker(svg, shape, x, y, color, f"{name}, {k} apart: {v[f'E{k}']:+.3f}")
x, y = points[0][1]
g.callout(svg, x, y, f"ZL {score['B']['ZL']['E1']:+.3f}, IT2a {score['B']['IT']['E1']:+.3f}, p = .001", 60, -20)
g.better_hint(svg, left, top, width, height, "inside", label="more alike")
g.legend(svg, left + width, 92, [(name, color) for name, color, _, _ in series])
bottom = g.footnote(svg, ["ZL3b-n, IT2a-n, Currier B (planted lines: ZL)", "t806_tie.py · Random(806)"],
                    g.host_specs(), ["The long-word check did not rule out split words."],
                    top + height + 40, "https://github.com/nmoinvaz/voynich-log")
(out / "t806.svg").write_text(svg.finish(bottom))
print("| Series | 1 apart | 2 apart | 3 apart |\n|---|---:|---:|---:|")
for name, _, _, v in series:
    print(f"| {name} | {v['E1']:+.3f} | {v['E2']:+.3f} | {v['E3']:+.3f} |")
