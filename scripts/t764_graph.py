"""Show the observed closing shares against their matched intervals."""
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t764"
rows = [[v.strip() for v in line.split("|")[1:-1]] for line in (out/"table.md").read_text().splitlines()
        if line.startswith(("| ZL |", "| GC |"))]
joins = dict(original="As read", text="Text only", labels="Labels only", full="Both")
if [r[:2] for r in rows] != [[reading, join] for reading in ("ZL", "GC") for join in joins]:
    raise ValueError("row order")


def x(value):
    if not .90 <= value <= .97:
        raise ValueError("outside scale")
    return 186 + (value-.90)*7600


svg = g.Svg(907)
svg.text(20, 28, "Joining doubtful spaces in running text changes the label comparison", 18, g.INK, weight="bold")
svg.text(20, 51, "The dot shows how often labels close. The bar spans 99% of matched text draws. The tick marks their mean.")
for i in range(8):
    svg.text(x(.9+i/100), 84, f"{90+i}%", 11, g.INK, "middle")
    svg.line(x(.9+i/100), 94, x(.9+i/100), 388, g.GRID)
svg.text(20, 84, "Reader", 11, g.INK, weight="bold")
svg.text(78, 84, "Join", 11, g.INK, weight="bold")
svg.text(746, 84, "Labels", 11, g.INK, weight="bold")
svg.text(809, 84, "Row 10c", 11, g.INK, weight="bold")
for i, r in enumerate(rows):
    reader, join = r[:2]
    y = 113+i*34+22*(i//4)
    if i % 4 == 0:
        svg.text(20, y+4, "ZL3b" if not i else "GC2a", 13, g.INK, weight="bold")
    label, mean = float(r[5]), float(r[8])
    lo, hi = map(float, r[9].split("-"))
    different = r[-1] == "contradicts"
    if different != (label < lo or label > hi):
        raise ValueError("rounded comparison")
    color = g.SERIES[int(different)]
    svg.text(78, y+4, joins[join], 12, g.INK)
    svg.line(x(lo), y, x(hi), y, g.INK_SOFT, 3)
    svg.line(x(mean), y-7, x(mean), y+7, g.INK, 2)
    g.marker(svg, "circle", x(label), y, color, f"{reader} · {join} · label {label:.3f}, matched {mean:.3f} [{lo:.3f}, {hi:.3f}]")
    svg.text(746, y+4, f"{100*label:.1f}%", 12, g.INK, tabular=True)
    svg.text(809, y+4, r[-1], 12, color, weight="bold")
svg.line(20, 243, 886, 243, g.GRID)
height = g.footnote(svg, ["t764_groups.py · seed 409", "table.md"], g.host_specs(),
                    ["2,000 matched draws per row. GC2a uses the same manuscript pages as ZL3b."],
                    402, "https://github.com/nmoinvaz/voynich-log")
result = svg.finish(height)
if len(ET.fromstring(result).findall(".//{*}title")) != len(rows):
    raise ValueError("missing point")
(out/"t764.svg").write_text(result)
