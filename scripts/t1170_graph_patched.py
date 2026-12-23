"""Show matched local slopes and page intervals for the six readings."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

root = Path(__file__).resolve().parents[1] / "results/t1170/replay"
report = (root / "tables.md").read_text().split("## Matched slopes")[1].split("Exploratory rule")[0]
data = {}
for line in report.strip().splitlines()[2:]:
    label, *stats = [s.strip() for s in line.split("|")[1:-1]]
    if "-" in label:
        data[label] = list(map(float, stats))
if len(data) != 6:
    raise ValueError("missing readings")

svg = g.Svg(890)
svg.text(16, 26, "First-third slopes on the same lines with two starting positions", 17, g.INK, weight="bold")
svg.text(16, 47, "Bars show 95% whole-page intervals. The first third is defined again after removing word 2.")
g.legend(svg, 868, 72, [("From word 2", g.SERIES[0]), ("From word 3", g.SERIES[1])])
x0, y0, width, height = 108, 104, 649, 6*52
x, y = g.axes(svg, x0, y0, width, height, (-1., 1.5), (.5, 6.5),
              "Local slope per unit of relative position (text SDs)", "Reading",
              xfmt=lambda v: f"{v:+.1f}" if abs(v) > 1e-8 else "0", yfmt=lambda v: " "*9)
svg.line(x(0), y0, x(0), y0+height, g.INK_SOFT, 1.3)
svg.text(x(0), y0-8, "No trend", 10, g.INK, "middle")
svg.text(855, y0-8, "Slope", 11, g.INK, "end", "bold")
svg.line(45, y(4.5), 855, y(4.5), g.INK_SOFT)
for i, (key, values) in enumerate(data.items()):
    center = y(6-i)
    svg.text(x0-9, center+4, key, 12, g.INK, "end", "bold" if i < 2 else "normal")
    for j, dy in enumerate((-9, 9)):
        cy, color = center+dy, g.SERIES[j]
        avg, lo, hi = values[3*j:3*j+3]
        if x(lo) < x0 or x(hi) > x0+width:
            raise ValueError("interval outside plot")
        svg.text(855, cy+4, f"{avg:+.4f}", 11, g.INK, "end", tabular=True)
        svg.line(x(lo), cy, x(hi), cy, color, 2)
        for endpoint in (lo, hi):
            svg.line(x(endpoint), cy-3, x(endpoint), cy+3, color)
        g.marker(svg, "circle", x(avg), cy, color, f"{key} · {avg:+.6f} ({lo:+.6f} to {hi:+.6f})")
h = g.footnote(svg, ["T688 readings", "t697_second.py · seed 663"], g.host_specs(),
               ["Exploratory. Only ZL A and B enter the rule. The readings share pages."],
               y0+height+56, "https://github.com/nmoinvaz/voynich-log")
(root / "t697.svg").write_text(svg.finish(h))
