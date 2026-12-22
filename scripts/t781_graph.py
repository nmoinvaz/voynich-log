"""T781: p of each test under both transcriptions."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t781"
tests = json.loads((out / "score.json").read_text())["tests"]
READINGS = (("ZL3b", g.SERIES[0], "circle"), ("IT2a", g.SERIES[3], "square"))
ROWS = (("points words", "7 or 8 points, words"), ("points bigrams", "7 or 8 points, bigrams"),
        ("dot words", "dotted or not, words"), ("dot bigrams", "dotted or not, bigrams"))

svg = g.Svg(820)
svg.text(18, 26, "No test shows paragraph text depending on its margin star", 18, g.INK, weight="bold")
svg.text(18, 50, "p of each test on quire 20. A pass needs ZL at or left of .0125 and IT2a at or left of .05.")
g.legend(svg, 790, 76, [(n, c) for n, c, _ in READINGS])
svg.text(790, 96, "circle ZL3b · square IT2a", 11, anchor="end")
box = (200, 110, 560, 240)
x, y = g.axes(svg, *box, (.005, 1, "log"), (0, len(ROWS)), "p, log scale (left is stronger)", "test",
              xfmt=lambda v: f"{v:g}", yfmt=lambda v: "")
for p, label in ((.0125, "ZL bar .0125"), (.05, "IT2a bar .05")):
    svg.line(x(p), box[1], x(p), box[1] + box[3], g.INK_SOFT, 1)
    svg.text(x(p) + 4, box[1] + 12, label, 10)
print("| Test | ZL3b p | IT2a p |\n|---|---|---|")
for i, (key, label) in enumerate(ROWS):
    yy = y(len(ROWS) - .5 - i)
    svg.text(box[0] - 36, yy + 4, label, 12, g.INK, anchor="end")
    for j, (name, color, shape) in enumerate(READINGS):
        p = tests[f"{name} {key}"]["p"]
        g.marker(svg, shape, x(p), yy + (j - .5) * 14, color, f"{name} · {label} · p {p:.4f}")
    print(f"| {label} | {tests[f'ZL3b {key}']['p']:.4f} | {tests[f'IT2a {key}']['p']:.4f} |")
near = tests["ZL3b dot words"]["p"]
g.callout(svg, x(near), y(1.5) - 7, f"closest, p {near:.3f}", dx=60, dy=-22)
height = g.footnote(svg, ["ZL3b-n · IT2a-n", "t781_stars.py · Random(781)"], g.host_specs(),
                    ["IT2a reads the same pages under ZL's star classes, so it is not a second sample."], 408,
                    "https://github.com/nmoinvaz/voynich-log")
(out / "t781.svg").write_text(svg.finish(height))
