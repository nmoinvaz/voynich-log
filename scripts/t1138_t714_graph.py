"""Compare the ending-link residual on exact, other and confirmed differing lines."""
from math import ceil
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

root = Path(__file__).resolve().parents[1] / "results/t1138/replay"
rows = (root / "tables.md").read_text().split("## Paired GC minus ZL")[1].split("Exploratory decision")[0]
data = {}
for line in rows.strip().splitlines()[2:]:
    sec, kind, label, avg, lo, hi = [s.strip() for s in line.split("|")[1:-1]]
    data[sec, kind, label] = float(avg), float(lo), float(hi)
if len(data) != 20:
    raise ValueError("incomplete comparison")
labels = [("identical", "Identical glyphs"), ("other", "All other lines"), ("different", "Confirmed differences")]
span = max(abs(value) for (_, _, key), values in data.items() if key in dict(labels) for value in values)
limit = ceil(1.08*span/.01)*.01
svg = g.Svg(916)
svg.text(16, 26, "GC minus ZL after rejoining the extra GC splits", 17, g.INK, weight="bold")
svg.text(16, 47, "The third row in each group omits unreadable lines from the second. Bars show 95% paired whole-page intervals.")
g.legend(svg, 896, 72, [("B", g.SERIES[0]), ("A", g.SERIES[1])])
x0, y0, width, height = 242, 104, 552, 6*55
x, y = g.axes(svg, x0, y0, width, height, (-limit, limit), (.5, 6.5),
              "Difference in T369 ratio R (GC − ZL)", "Word counts",
              xfmt=lambda v: f"{v:+.2f}" if abs(v) > 1e-8 else "0", yfmt=lambda v: " "*31)
svg.line(x(0), y0, x(0), y0+height, g.INK_SOFT, 1.3)
svg.text(x(0), y0-8, "Same R", 10, g.INK, "middle")
svg.text(886, y0-8, "Estimate", 11, g.INK, "end", "bold")
svg.line(54, y(3.5), 886, y(3.5), g.INK_SOFT)
for i, kind in enumerate(("differ", "agree")):
    cy = y(5-3*i)
    svg.text(51, cy-27, "Counts", 12, g.INK, "start", "bold")
    svg.text(51, cy-10, kind, 12, g.INK, "start", "bold")
    for k, (key, title) in enumerate(labels):
        center = y(6-k-3*i)
        svg.text(x0-10, center+4, title, 11, g.INK, "end")
        for j, sec in enumerate("BA"):
            cy, color = center+(-9 if not j else 9), g.SERIES[j]
            avg, lo, hi = data[sec, kind, key]
            if x(lo) < x0 or x(hi) > x0+width:
                raise ValueError("interval outside plot")
            svg.text(886, cy+4, f"{avg:+.4f}", 11, g.INK, "end", tabular=True)
            svg.line(x(lo), cy, x(hi), cy, color, 2)
            for endpoint in (lo, hi):
                svg.line(x(endpoint), cy-3, x(endpoint), cy+3, color)
            g.marker(svg, "circle", x(avg), cy, color, f"{sec} · {kind} · {title} · {avg:+.6f} ({lo:+.6f} to {hi:+.6f})")
h = g.footnote(svg, ["T713 samples", "t714_glyphs.py · seed 709"], g.host_specs(),
               ["Exploratory. Only B on differing counts decides. Agreeing lines use the original readings."],
               y0+height+56, "https://github.com/nmoinvaz/voynich-log")
(root / "t714.svg").write_text(svg.finish(h))
