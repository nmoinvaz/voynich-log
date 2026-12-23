"""Plot the paired residual intervals after each separate boundary restoration."""
from math import ceil
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

root = Path(__file__).resolve().parents[1] / "results/t1139/replay"
rows = (root / "tables.md").read_text().split("## Paired differences")[1].split("Exploratory decision")[0]
data = {}
for line in rows.strip().splitlines()[2:]:
    sec, label, avg, lo, hi, *_ = [s.strip() for s in line.split("|")[1:-1]]
    data[sec, label] = float(avg), float(lo), float(hi)
if len(data) != 10:
    raise ValueError("incomplete comparison")
labels = [("none", "Rejoined GC"), ("merge", "Undo merges"), ("shift", "Undo shifts"),
          ("complex", "Undo complex spans"), ("all", "Restore all boundaries")]
span = max(abs(v) for values in data.values() for v in values)
limit = ceil(1.08*span/.005)*.005
svg = g.Svg(916)
svg.text(16, 26, "GC minus ZL after restoring each kind of boundary", 17, g.INK, weight="bold")
svg.text(16, 47, "Each edit starts from rejoined GC on lines with identical glyphs and differing word counts. Bars are 95% paired page intervals.")
g.legend(svg, 896, 72, [("B", g.SERIES[0]), ("A", g.SERIES[1])])
x0, y0, width, height = 204, 104, 590, 5*52
x, y = g.axes(svg, x0, y0, width, height, (-limit, limit), (.5, 5.5),
              "Difference in T369 ratio R (GC − ZL)", "Restoration",
              xfmt=lambda v: f"{v:+.3f}" if abs(v) > 1e-8 else "0", yfmt=lambda v: " "*25)
svg.line(x(0), y0, x(0), y0+height, g.INK_SOFT, 1.3)
svg.text(x(0), y0-8, "Same R", 10, g.INK, "middle")
svg.text(886, y0-8, "Estimate", 11, g.INK, "end", "bold")
for i, (key, title) in enumerate(labels):
    center = y(5-i)
    svg.text(x0-10, center+4, title, 11, g.INK, "end")
    for j, sec in enumerate("BA"):
        cy, color = center+(-9 if not j else 9), g.SERIES[j]
        avg, lo, hi = data[sec, key]
        if x(lo) < x0 or x(hi) > x0+width:
            raise ValueError("interval outside plot")
        svg.text(886, cy+4, f"{avg:+.4f}", 11, g.INK, "end", tabular=True)
        svg.line(x(lo), cy, x(hi), cy, color, 2)
        for endpoint in (lo, hi):
            svg.line(x(endpoint), cy-3, x(endpoint), cy+3, color)
        g.marker(svg, "circle", x(avg), cy, color, f"{sec} · {title} · {avg:+.6f} ({lo:+.6f} to {hi:+.6f})")
h = g.footnote(svg, ["T714 samples", "t722_kinds.py · seed 709"], g.host_specs(),
               ["Exploratory. Only B decides. Restoring all boundaries is the exact zero control."],
               y0+height+56, "https://github.com/nmoinvaz/voynich-log")
(root / "t722.svg").write_text(svg.finish(h))
