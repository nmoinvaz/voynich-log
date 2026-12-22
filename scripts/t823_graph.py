"""T823: the length tie by where the two words stand, from a line's start to the next line."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t823"
score, where = (json.loads((out / f"{n}.json").read_text()) for n in ("score", "where"))
places = [("first + second", lambda n: score[f"{n}, opener"]["W"]),
          ("mid-line †", lambda n: where[f"{n}, mid-line"]["r"]),
          ("two before last †", lambda n: where[f"{n}, the pair before the last"]["r"]),
          ("penultimate + last", lambda n: score[f"{n}, line break"]["W"]),
          ("last + next line's first", lambda n: score[f"{n}, line break"]["X"])]
series = [("ZL", "ZL", g.SERIES[0], "circle"), ("IT2a", "IT", g.SERIES[1], "square")]

svg = g.Svg(760)
svg.text(18, 26, "In B, the length tie is all but gone at the last word of a line", 17, g.INK, weight="bold")
svg.text(18, 48, "Correlation of the lengths of two neighboring words, after page and position means. "
                 "0 is words exchanged.")
svg.text(18, 66, "† measured after the score, as a check on the code. The verdict is untestable.")
left, top, width, height = 80, 110, 640, 300
xmap, ymap = g.axes(svg, left, top, width, height, (.5, 5.5), (-.04, .2), "the two words, in line order",
                    "correlation of length (higher is more alike)", xfmt=lambda v: "",
                    yfmt=lambda v: f"{v:.2f}")
for i, (label, _) in enumerate(places):
    svg.text(xmap(i + 1), top + height + 18, label, anchor="middle")
svg.line(left, ymap(0), left + width, ymap(0), g.INK_SOFT)
points = {j: {i: (xmap(i + 1), ymap(value(key))) for i, (_, value) in enumerate(places)}
          for j, (_, key, _, _) in enumerate(series)}
spread = g.dodge_markers(points, step=12.0, tol=9.0)
for j, (name, key, color, shape) in enumerate(series):
    path = " ".join(f"{x:.1f},{y:.1f}" for x, y in points[j].values())
    svg.add(f'<polyline points="{path}" fill="none" stroke="{color}" stroke-width="2"/>')
    for i, (x, y) in spread[j].items():
        g.marker(svg, shape, x, y, color, f"{name}, {places[i][0]}: {places[i][1](key):+.3f}")
x, y = spread[0][3]
w = score["ZL, line break"]
g.callout(svg, x, y, f"ZL {w['W']:+.3f}, p = {w['pW']:.2f}", -50, 40)
g.better_hint(svg, left, top, width, height, "inside", label="more alike")
g.legend(svg, left + width, 92, [(name, color) for name, _, color, _ in series])
bottom = g.footnote(svg, ["ZL3b-n, IT2a-n, Currier B",
                          "t823_reset.py, t823_where.py · Random(823)"],
                    g.host_specs(), ["The five points use different sets of lines."],
                    top + height + 56, "https://github.com/nmoinvaz/voynich-log")
(out / "t823.svg").write_text(svg.finish(bottom))
print("| Words | ZL | IT2a |\n|---|---:|---:|")
for label, value in places:
    print(f"| {label} | {value('ZL'):+.3f} | {value('IT'):+.3f} |")
