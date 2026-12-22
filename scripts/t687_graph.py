"""Show recovery of the fixed slope on permuted interiors."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

root = Path(__file__).resolve().parents[1] / "results/t687"
report = (root / "tables.md").read_text()
trials = report.split("## Planted slopes")[1].strip().splitlines()[2:]
data = []
for line in trials:
    key, total, low, high, upper, detected = (s.strip() for s in line.split("|")[1:-1])
    data.append((key, int(detected), int(total)))
if [r[0] for r in data] != ["B3", "D3", "H1", "ZL3b-B"] or any(n != 20 for _, _, n in data):
    raise ValueError("unexpected controls")

svg = g.Svg(850)
svg.text(18, 28, "Only D3 missed the required recovery rate", 18, g.INK, weight="bold")
svg.text(18, 51, "Each trial added a decline of 0.2 text SD to shuffled lengths. The full page interval had to lie below zero.")
x0, y0, width, height = 100, 94, 655, 164
x, y = g.axes(svg, x0, y0, width, height, (0, 20), (.5, 4.5),
              "Trials with a negative 95% interval", "Text", xfmt=lambda v: f"{v:g}", yfmt=lambda v: " "*9)
svg.line(x(18), y0, x(18), y0+height, g.INK_SOFT, 1.5)
svg.text(x(18), y0-9, "18 required", 11, g.INK, "middle")
for i, (key, count, total) in enumerate(data):
    cy = y(4-i)
    color = g.SERIES[int(count < 18)]
    svg.text(x0-9, cy+4, key, 12, g.INK, "end", tabular=True)
    svg.line(x0, cy, x(count), cy, color, 3)
    g.marker(svg, "circle", x(count), cy, color, f"{key} · {count} of {total}")
    svg.text(x(count)+12, cy+4, f"{count}/{total}", 12, g.INK, weight="bold", tabular=True)
h = g.footnote(svg, ["T652 panel and ZL3b B", "t687_slope.py · seed 663"], g.host_specs(),
               ["Control data only. The test stopped before any observed interior slopes."],
               y0+height+55, "https://github.com/nmoinvaz/voynich-log")
(root / "t687.svg").write_text(svg.finish(h))
