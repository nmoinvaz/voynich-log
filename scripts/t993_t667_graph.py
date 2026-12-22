"""Show primary standardized contrasts and percentile intervals in the frozen panel."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

root = Path(__file__).resolve().parents[1] / "results/t993/t667"
report = (root / "tables.md").read_text()
block = report.split("## Main comparisons")[1].split("##")[0]
data = []
for line in block.strip().splitlines()[2:]:
    text, pages, count, avg, lo, hi, _, _ = [s.strip() for s in line.split("|")[1:-1]]
    data.append((text, float(avg), float(lo), float(hi), count))
if len(data) != 27 or len(set(r[0] for r in data)) != len(data):
    raise ValueError("incomplete contrast table")
panel = sorted([r for r in data if "-" not in r[0]], key=lambda r: r[1])
ordered = panel + [r for r in data if "-" in r[0]]
svg = g.Svg(890)
svg.text(16, 26, "Last words in B are shorter than the other words on their lines", 17, g.INK, weight="bold")
svg.text(16, 47, "Dots show mean D on continuing lines. Bars give 95% intervals from 2,000 whole-page bootstrap draws.")
g.legend(svg, 868, 72, [("Prose manuscript", g.SERIES[0]), ("ZL", g.SERIES[1]),
                       ("Other readings", g.SERIES[-1])])
x0, y0, width, height = 99, 104, 658, 28*22
x, y = g.axes(svg, x0, y0, width, height, (-.5, .5), (.5, 28.5),
              "Last length minus mean of other lengths (text SDs)", "Text or reading",
              xfmt=lambda v: f"{v:+.1f}" if abs(v) > 1e-8 else "0", yfmt=lambda v: " "*9)
svg.line(x(0), y0, x(0), y0+height, g.INK_SOFT, 1.3)
svg.text(x(0), y0-8, "Equal length", 10, g.INK, "middle")
svg.text(855, y0-8, "Mean D", 11, g.INK, "end", "bold")
svg.line(x0-65, y(7), 855, y(7), g.INK_SOFT)
g.better_arrow(svg, x0+width+75, y0+height+30, x0+width+10, y0+height+30, label="shorter")
print("| Text | Lines | Mean D | Low | High |\n|---|---:|---:|---:|---:|")
for i, (name, center, lo, hi, count) in enumerate(ordered):
    cy = y(28-i-int(i >= len(panel)))
    color = g.SERIES[0 if i < len(panel) else 1 if name.startswith("ZL") else -1]
    svg.text(x0-9, cy+4, name, 11, g.INK, "end", tabular=True)
    svg.text(855, cy+4, f"{center:+.4f}", 11, g.INK, "end", tabular=True)
    svg.line(x(lo), cy, x(hi), cy, color, 2)
    for endpoint in (lo, hi):
        svg.line(x(endpoint), cy-3, x(endpoint), cy+3, color)
    g.marker(svg, "circle", x(center), cy, color,
             f"{name} · {count} lines · {center:+.6f} ({lo:+.6f} to {hi:+.6f})")
    if not i:
        g.callout(svg, x(center), cy, "Lowest prose mean", dx=-74, dy=-10)
    if name == "ZL3b-B":
        g.callout(svg, x(center), cy, "Below panel", dx=66, dy=-8)
    print(f"| {name} | {count} | {center:+.6f} | {lo:+.6f} | {hi:+.6f} |")
h = g.footnote(svg, ["T652 panel and ZL3b, IT2a, GC2a", "t667_length.py · seed 663"], g.host_specs(),
               ["The ZL B interval overlaps D4. The three readings describe the same pages."],
               y0+height+56, "https://github.com/nmoinvaz/voynich-log")
(root / "t667.svg").write_text(svg.finish(h))
