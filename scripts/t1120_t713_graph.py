"""Plot paired differences and their interaction on common pages."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

root = Path(__file__).resolve().parents[1] / "results/t1120/replay"
rows = (root / "tables.md").read_text().split("## Common page draws")[1].split("Exploratory decision")[0]
data = {}
for line in rows.strip().splitlines()[2:]:
    sec, label, avg, lo, hi = [s.strip() for s in line.split("|")[1:-1]]
    data[sec, label] = float(avg), float(lo), float(hi)
if len(data) != 26:
    raise ValueError("incomplete comparison")

svg = g.Svg(920)
svg.text(16, 26, "The ending link before and after changing GC split boundaries", 17, g.INK, weight="bold")
svg.text(16, 47, "Dots show differences in R. Bars give 95% intervals from 2,000 paired draws of whole pages.")
g.legend(svg, 900, 72, [("A", g.SERIES[0]), ("B", g.SERIES[1])])
x0, y0, width, height = 244, 104, 558, 5*59
x, y = g.axes(svg, x0, y0, width, height, (-.10, .10), (.5, 5.5),
              "Difference in T369 ratio R", "Paired contrast",
              xfmt=lambda v: f"{v:+.2f}" if abs(v) > 1e-8 else "0", yfmt=lambda v: " "*31)
svg.line(x(0), y0, x(0), y0+height, g.INK_SOFT, 1.3)
svg.text(x(0), y0-8, "No difference", 10, g.INK, "middle")
svg.text(890, y0-8, "Estimate", 11, g.INK, "end", "bold")
labels = [("Agree GC−ZL", "Counts agree · GC − ZL"), ("Differ GC−ZL", "Counts differ · GC − ZL"),
          ("Interaction", "Interaction · differ − agree"), ("Joined GC−ZL", "Rejoined GC − ZL"),
          ("GC−split ZL", "GC − split ZL")]
for i, (label, title) in enumerate(labels):
    center = y(5-i)
    svg.text(x0-10, center+4, title, 12, g.INK, "end", "bold" if i in (2, 3) else "normal")
    for j, sec in enumerate("AB"):
        cy, color = center+(-10 if not j else 10), g.SERIES[j]
        avg, lo, hi = data[sec, label]
        if x(lo) < x0 or x(hi) > x0+width:
            raise ValueError("interval outside plot")
        svg.text(890, cy+4, f"{avg:+.4f}", 11, g.INK, "end", tabular=True)
        svg.line(x(lo), cy, x(hi), cy, color, 2)
        for endpoint in (lo, hi):
            svg.line(x(endpoint), cy-3, x(endpoint), cy+3, color)
        g.marker(svg, "circle", x(avg), cy, color, f"{sec} · {label} · {avg:+.6f} ({lo:+.6f} to {hi:+.6f})")
h = g.footnote(svg, ["T709 samples", "t713_splits.py · seed 709"], g.host_specs(),
               ["Exploratory. Only A decides. The two edits apply separately on lines with differing counts."],
               y0+height+56, "https://github.com/nmoinvaz/voynich-log")
(root / "t713.svg").write_text(svg.finish(h))
