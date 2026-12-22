"""Compare original and filtered first-word contrasts across ZL sections."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

root = Path(__file__).resolve().parents[1] / "results/t704"
report = (root / "tables.md").read_text().split("## Voynich readings")[1].split("##")[0]
data = {}
for line in report.strip().splitlines()[2:]:
    label, variant, pages, count, lost, avg, lo, hi = [s.strip() for s in line.split("|")[1:-1]]
    if label.startswith("ZL"):
        data[variant, label[-1]] = int(count), float(avg), float(lo), float(hi)
if len(data) != 10:
    raise ValueError("missing ZL variants")

svg = g.Svg(880)
svg.text(16, 26, "First-word length after filtering lines or deleting initial glyphs", 17, g.INK, weight="bold")
svg.text(16, 47, "Dots mark mean D. Bars show 95% whole-page intervals. Selective deletion affects y and t at the start of any word.")
g.legend(svg, 858, 72, [("ZL A", g.SERIES[0]), ("ZL B", g.SERIES[1])])
x0, y0, width, height = 242, 104, 503, 5*59
x, y = g.axes(svg, x0, y0, width, height, (-.2, .4), (.5, 5.5),
              "Opener minus mean of the remaining words (text SDs)", "Variant",
              xfmt=lambda v: f"{v:+.1f}" if abs(v) > 1e-8 else "0", yfmt=lambda v: " "*31)
svg.line(x(0), y0, x(0), y0+height, g.INK_SOFT, 1.3)
svg.text(x(0), y0-8, "Equal length", 10, g.INK, "middle")
svg.text(848, y0-8, "Mean D", 11, g.INK, "end", "bold")
labels = {"i": "Original", "ii": "No paragraph starts", "iii": "Delete initial y or t",
          "iv": "No y or t openers", "v": "No starts and delete y or t"}
for i, (variant, label) in enumerate(labels.items()):
    center = y(5-i)
    svg.text(x0-10, center+4, f"{variant} · {label}", 12, g.INK, "end")
    for j, sec in enumerate("AB"):
        cy, color = center+(-10 if sec == "A" else 10), g.SERIES[j]
        count, avg, lo, hi = data[variant, sec]
        if x(lo) < x0 or x(hi) > x0+width:
            raise ValueError("interval outside plot")
        svg.text(848, cy+4, f"{avg:+.4f}", 11, g.INK, "end", tabular=True)
        svg.line(x(lo), cy, x(hi), cy, color, 2)
        for endpoint in (lo, hi):
            svg.line(x(endpoint), cy-3, x(endpoint), cy+3, color)
        g.marker(svg, "circle", x(avg), cy, color, f"ZL {sec} · {count} lines · {avg:+.6f} ({lo:+.6f} to {hi:+.6f})")
h = g.footnote(svg, ["T667 samples", "t704_first.py · seed 663"], g.host_specs(),
               ["Exploratory comparison. The original first-word result motivated the choice of variants."],
               y0+height+56, "https://github.com/nmoinvaz/voynich-log")
(root / "t704.svg").write_text(svg.finish(h))
