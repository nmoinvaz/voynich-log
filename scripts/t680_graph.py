"""Compare observed odds with the central spread under within-line exchanges."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

root = Path(__file__).resolve().parents[1] / "results/t680"
section = (root / "tables.md").read_text().split("## Position tests")[1].split("##")[0]
data = []
for line in section.splitlines():
    fields = [s.strip() for s in line.split("|")[1:-1]]
    if len(fields) == 16 and fields[1] == "continuing" and (fields[2] == "AB" or fields[3] == "1"):
        data.append((fields[0], fields[2], fields[3], *map(float, fields[-5:-1])))
if len(data) != 8:
    raise ValueError("missing position rows")

svg = g.Svg(855)
svg.text(18, 25, "Uncertain spaces before the last word on continuing lines", 17, g.INK, weight="bold")
svg.text(18, 47, "Gray bars span the central 95% of shuffled odds ratios. Only GC2a, A and B pooled, decides.")
g.legend(svg, 820, 71, [("Observed", g.SERIES[0]), ("Shuffle mean", g.SERIES[-1])])
box = (190, 99, 555, 320)
x, y = g.axes(svg, *box, (.4, 2.8), (.5, 8.5), "Odds ratio for an uncertain space", "Reading and position",
              xfmt=lambda v: f"{v:g}", yfmt=lambda v: " "*22)
svg.line(x(1.5), box[1], x(1.5), box[1]+box[3], g.INK_SOFT, 1.5)
svg.text(x(1.5), 90, "1.5 threshold", 11, g.INK, "middle")
g.better_hint(svg, *box, "axis", label="higher")
print("| Reading | Section | Gap | Observed | Mean | Low | High |\n|---|---|---|---:|---:|---:|---:|")
for i, (name, section, pos, odds, mean, low, high) in enumerate(data):
    print(f"| {name} | {section} | {pos} | {odds} | {mean} | {low} | {high} |")
    label = f"{name} · {section} · " + ("last" if pos == "1" else "one earlier")
    cy = y(8-i)
    svg.text(179, cy+4, label, 12, g.INK, "end")
    svg.line(x(low), cy, x(high), cy, g.SERIES[-1], 2)
    for v in (low, high):
        svg.line(x(v), cy-5, x(v), cy+5, g.SERIES[-1], 2)
    offset = 6 if abs(x(odds)-x(mean)) < 14 else 0
    g.marker(svg, "circle", x(mean), cy+offset, g.SERIES[-1], f"{label} · mean {mean}")
    g.marker(svg, "circle", x(odds), cy-offset, g.SERIES[0], f"{label} · observed {odds}")
    if name == "GC2a" and section == "AB" and pos == "1":
        g.callout(svg, x(odds), cy, f"{odds:.3f}", dx=49, dy=-10)
    else:
        svg.text(max(x(odds), x(high))+10, cy+4, f"{odds:.3f}", 11, g.INK, tabular=True)
height = g.footnote(svg, ["Native ZL3b and GC2a marks", "t680_spaces.py · Random(680)"], g.host_specs(),
                    ["An uncertainty mark is an editorial judgment. Physical distances were not measured."],
                    465, "https://github.com/nmoinvaz/voynich-log")
(root / "t680.svg").write_text(svg.finish(height))
