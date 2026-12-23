"""Plot common versus unattested spellings and page intervals from the tables."""
from math import log2
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

root = Path(__file__).resolve().parents[1] / "results/t1179/replay"
table = (root / "tables.md").read_text().split("## Doubtful marks\n\n")[1].split("\n\n")[0]
rows = [[field.strip() for field in line.split("|")[1:-1]] for line in table.splitlines()[2:]]
names = {"All": "All gaps", "A": "Section A", "B": "Section B",
         "Gallows": "o before gallows", "Pieces": "Both pieces attested"}
if [r[:2] for r in rows] != [[sample, name] for sample in names for name in ("ZL", "GC")]:
    raise ValueError("unexpected comparison order")


def x(value):
    return 258 + 74*log2(value)


svg = g.Svg(1024)
svg.text(18, 29, "Readers more often doubt a gap when the joined spelling recurs", 18, g.INK, weight="bold")
svg.text(18, 54, "The joined word appears at least five times on other pages versus never. Each estimate adjusts for page and adjacent glyph classes.")
svg.text(18, 74, "Bars span the central 95% of whole-page bootstrap draws. Only the pooled comparison decides.")
for at, label in ((18, "Sample"), (162, "Reading"), (780, "Odds ratio"), (875, "Page interval")):
    svg.text(at, 107, label, 12, g.INK, weight="bold")
for v in (1, 2, 4, 8, 16, 32, 64):
    svg.line(x(v), 115, x(v), 464, g.INK_SOFT if v == 1 else g.GRID, 1.5 if v == 1 else 1)
    svg.text(x(v), 484, str(v), 12, g.INK, "middle")
svg.text(x(1), 107, "Equal odds", 11, g.INK, "middle")
for j, (group, name, *fields) in enumerate(rows):
    estimate, low, high = map(float, fields[-4:-1])
    if not 1 <= low <= estimate <= high <= 96:
        raise ValueError("adjust plot limits")
    k = j % 2
    y = 135 + (j//2)*72 + k*27
    if k == 0:
        svg.text(18, y+17, names[group], 12, g.INK, weight="bold" if j == 0 else "normal")
        if j:
            svg.line(18, y-22, 1002, y-22, g.GRID)
    color = g.SERIES[k]
    svg.text(162, y+4, ("ZL3b", "GC2a")[k], 12, g.INK)
    svg.line(x(low), y, x(high), y, color, 2)
    for endpoint in (low, high):
        svg.line(x(endpoint), y-4, x(endpoint), y+4, color, 2)
    g.marker(svg, ("circle", "diamond")[k], x(estimate), y, color, f"{group} {name} · {estimate}")
    svg.text(836, y+4, f"{estimate:.2f}", 13, g.INK, "end", "bold", tabular=True)
    svg.text(875, y+4, f"[{low:.2f}, {high:.2f}]", 12, g.INK, tabular=True)
svg.text(480, 507, "Adjusted odds ratio for a doubtful mark · logarithmic scale", 12, g.INK, "middle")
height = g.footnote(svg, ["T735 gaps", "T745 classes", "t749_gaps.py · seed 749"], None,
                    ["Exploratory. The analysis measures editorial marks and leaves the physical space unmeasured."],
                    521, "https://github.com/nmoinvaz/voynich-log")
result = svg.finish(height)
if len(ET.fromstring(result).findall(".//{*}title")) != len(rows):
    raise ValueError("missing plotted estimate")
(root / "t749.svg").write_text(result)
