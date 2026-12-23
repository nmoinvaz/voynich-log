"""Plot paired intervals for the boundary restorations and native gap comparison."""
from math import ceil
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

root = Path(__file__).resolve().parents[1] / "results/t1173/replay"
report = (root / "tables.md").read_text()


def records(name):
    rows = report.split("## "+name+"\n")[1].strip().split("\n\n")[0]
    for line in rows.splitlines()[2:]:
        yield [s.strip() for s in line.split("|")[1:-1]]


svg = g.Svg(916)
svg.text(16, 26, "When GC divides one ZL word into three", 17, g.INK, weight="bold")
svg.text(16, 47, "Paired 95% page intervals. The top panel changes the boundaries. The lower panel uses GC’s original uncertainty marks.")
g.legend(svg, 894, 72, [("B", g.SERIES[0]), ("A", g.SERIES[1])])


def panel(values, labels, offset, unit, axis, ylabel, fmt):
    span = max(abs(v) for triplet in values.values() for v in triplet)
    limit = ceil(1.08*span/unit)*unit
    height = len(labels)*60
    x, y = g.axes(svg, 218, offset, 576, height, (-limit, limit), (.5, len(labels)+.5),
                  axis, ylabel, xfmt=lambda v: format(v, fmt) if abs(v) > 1e-8 else "0",
                  yfmt=lambda v: " "*26)
    svg.line(x(0), offset, x(0), offset+height, g.INK_SOFT, 1.3)
    svg.text(886, offset-7, "Estimate", 11, g.INK, "end", "bold")
    for i, (key, title) in enumerate(labels):
        center = y(len(labels)-i)
        svg.text(208, center+4, title, 11, g.INK, "end")
        for j, sec in enumerate("BA"):
            cy, color = center+(-9 if not j else 9), g.SERIES[j]
            avg, lo, hi = values[sec, key]
            if x(lo) < 218 or x(hi) > 794:
                raise ValueError("interval outside plot")
            svg.text(886, cy+4, f"{avg:+.4f}", 11, g.INK, "end", tabular=True)
            svg.line(x(lo), cy, x(hi), cy, color, 2)
            for endpoint in (lo, hi):
                svg.line(x(endpoint), cy-3, x(endpoint), cy+3, color)
            g.marker(svg, "circle", x(avg), cy, color, f"{sec} · {title} · {avg:+.6f} ({lo:+.6f} to {hi:+.6f})")


effects = {(sec, name): tuple(map(float, vals[:3])) for sec, name, *vals in records("Ending contrasts")}
gaps = {(sec, "gaps"): tuple(map(float, vals)) for sec, _, _, *vals in records("Uncertainty contrasts")}
panel(effects, [("none", "Rejoined GC"), ("thirds", "Restore only 1:3 spans"),
                ("remaining", "Restore other complex spans")], 104, .005, "Ending ratio R (GC − ZL)", "Edit", "+.3f")
panel(gaps, [("gaps", "1:3 minus 1:2")], 378, .05, "Difference in the share of gaps marked uncertain", "Gaps", "+.2f")
h = g.footnote(svg, ["T722 sample", "t728_thirds.py · seeds 709 and 728"], g.host_specs(),
               ["Exploratory. Only GC’s marks in B decide. The marks do not measure physical distances."],
               496, "https://github.com/nmoinvaz/voynich-log")
(root / "t728.svg").write_text(svg.finish(h))
