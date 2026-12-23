"""Show reader differences on the same page resamples."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

root = Path(__file__).resolve().parents[1] / "results/t1119/replay"
report = (root / "tables.md").read_text().split("## Paired differences")[1].split("Exploratory decision")[0]
data = {}
for line in report.strip().splitlines()[2:]:
    section, group, label, avg, lo, hi = [s.strip() for s in line.split("|")[1:-1]]
    data[section, group, label] = float(avg), float(lo), float(hi)
if len(data) != 8:
    raise ValueError("missing intervals")

svg = g.Svg(880)
svg.text(16, 26, "Differences in the ending link by agreement on word count", 17, g.INK, weight="bold")
svg.text(16, 47, "Each dot compares one reading to ZL. Bars show 95% intervals from 2,000 paired whole-page draws.")
g.legend(svg, 858, 72, [("IT2a − ZL", g.SERIES[0]), ("GC2a − ZL", g.SERIES[1])])
x0, y0, width, height = 185, 104, 560, 4*66
x, y = g.axes(svg, x0, y0, width, height, (-.10, .10), (.5, 4.5),
              "Difference in T369 ratio R", "Section and group",
              xfmt=lambda v: f"{v:+.2f}" if abs(v) > 1e-8 else "0", yfmt=lambda v: " "*21)
svg.line(x(0), y0, x(0), y0+height, g.INK_SOFT, 1.3)
svg.text(x(0), y0-8, "Same R", 10, g.INK, "middle")
svg.text(848, y0-8, "Difference", 11, g.INK, "end", "bold")
svg.line(49, y(2.5), 848, y(2.5), g.INK_SOFT)
groups = [(section, label) for section in "AB" for label in ("agree", "differ")]
for i, (section, group) in enumerate(groups):
    center = y(4-i)
    svg.text(x0-10, center+4, f"{section} · Counts {group}", 12, g.INK, "end", "bold" if i < 2 else "normal")
    for j, label in enumerate(("IT2a−ZL", "GC2a−ZL")):
        cy, color = center+(-11 if not j else 11), g.SERIES[j]
        avg, lo, hi = data[section, group, label]
        if x(lo) < x0 or x(hi) > x0+width:
            raise ValueError("interval outside plot")
        svg.text(848, cy+4, f"{avg:+.4f}", 11, g.INK, "end", tabular=True)
        svg.line(x(lo), cy, x(hi), cy, color, 2)
        for endpoint in (lo, hi):
            svg.line(x(endpoint), cy-3, x(endpoint), cy+3, color)
        g.marker(svg, "circle", x(avg), cy, color, f"{label} · {avg:+.6f} ({lo:+.6f} to {hi:+.6f})")
h = g.footnote(svg, ["T369 on ZL, IT2a and GC2a", "t709_spaces.py · seed 709"], g.host_specs(),
               ["Exploratory. Only A decides. Equal counts can mask different boundaries."],
               y0+height+56, "https://github.com/nmoinvaz/voynich-log")
(root / "t709.svg").write_text(svg.finish(h))
