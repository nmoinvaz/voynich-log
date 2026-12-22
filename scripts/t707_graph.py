"""Show ZL's opening shares next to the exchange ratios."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t707"
data = (out / "tables.md").read_text().split("## Positions")[1].split("## Individual")[0]
rows = [[s.strip() for s in line.split("|")[1:-1]] for line in data.splitlines()
        if line.startswith("| ZL3b | AB |")]
if len(rows) != 4:
    raise ValueError("missing pooled positions")
svg = g.Svg(945)
svg.text(19, 27, "Similar shares of opening pairs can give different ratios", 19, g.INK, weight="bold")
svg.text(19, 51, "ZL3b, both sections. The bars on the right show 95% page intervals. The first transition is descriptive.")
g.legend(svg, 445, 80, [("Observed", g.SERIES[0]), ("Expected", g.SERIES[-1])])
svg.text(710, 80, "Observed / expected", 13, g.INK, "middle", weight="bold")
box = (112, 101, 302, 216)
x, y = g.axes(svg, *box, (0, 30), (.5, 4.5), "Share of adjacent lines (%)", "Position",
              xfmt=lambda v: f"{v:g}", yfmt=lambda v: " "*11)
right = (538, 101, 326, 216)
ratio, _ = g.axes(svg, *right, (.8, 3.3), (.5, 4.5), "Ratio", "Position",
                  xfmt=lambda v: f"{v:g}", yfmt=lambda v: " ")
svg.line(ratio(1), 101, ratio(1), 317, g.INK_SOFT, 1.5)
g.better_hint(svg, *right, "axis", label="larger")
print("| Position | Observed | Expected | Ratio | Low | High |\n|---|---|---|---:|---:|---:|")
for i, r in enumerate(rows):
    label = ["1 → 2 *", "2 → 3", "Middle", "Last"][i]
    o, e = (float(v.strip("%")) for v in r[-2:])
    center, lo, hi = map(float, r[7:10])
    print(f"| {label} | {o}% | {e}% | {center} | {lo} | {hi} |")
    cy = y(4-i)
    svg.text(102, cy+4, label, 12, g.INK, "end")
    for j, value in enumerate((o, e)):
        h = cy - 10 + j*20
        color = g.SERIES[-j]
        svg.line(x(0), h, x(value), h, color, 3)
        g.marker(svg, "circle", x(value), h, color, f"{label} · {value:.2f}%")
        svg.text(x(value)+10, h+4, f"{value:.1f}%", 11, g.INK, tabular=True)
    color = g.SERIES[0] if i else g.SERIES[-1]
    svg.line(ratio(lo), cy, ratio(hi), cy, color, 2)
    for v in (lo, hi):
        svg.line(ratio(v), cy-5, ratio(v), cy+5, color, 2)
    g.marker(svg, "circle", ratio(center), cy, color, f"{label} · {center:.3f} [{lo:.3f}, {hi:.3f}]")
    if i == 2:
        g.callout(svg, ratio(center), cy, f"{center:.2f}", dx=40, dy=-14)
    else:
        svg.text(ratio(hi)+11, cy+4, f"{center:.2f}", 12, g.INK, tabular=True)
height = g.footnote(svg, ["ZL3b-n · T658 classes", "t707_position.py · seeds 707 and 1707"], g.host_specs(),
                    ["* The first transition missed the detection threshold by two pairs. Last excludes short paragraphs."],
                    375, "https://github.com/nmoinvaz/voynich-log")
(out / "t707.svg").write_text(svg.finish(height))
