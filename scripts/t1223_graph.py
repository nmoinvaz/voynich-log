"""Display section-pooled estimates and their separate gate outcomes."""
from math import log10
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t1223/replay"


def extract(file, heading):
    block = (out / file).read_text().split("## "+heading+"\n\n")[1].split("\n\n")[0]
    return [[v.strip() for v in line.split("|")[1:-1]] for line in block.splitlines()[2:]]


gates = extract("gate.md", "Gate")
records = extract("tables.md", "Pooled estimates")
if len(gates) != 4 or [r[:2] for r in gates] != [r[:2] for r in records]:
    raise ValueError("comparison order")

svg = g.Svg(907)
svg.text(20, 29, "Doubtful spaces across pages in the same section", 18, g.INK, weight="bold")
svg.text(20, 52, "Each reader needed 16 detections in 20 copies. Intervals span the central 95% of whole-page draws.")
for j, (title, subtitle, limit, ticks) in enumerate([
    ("Older divisions · descriptive only", "Earlier readers join a gap marked by both modern readers versus neither.",
     650, [1, 2, 5, 10, 20, 50, 100, 200, 500]),
    ("Length comparison · passed", "Modern readers flag a recurring versus unseen join, matching both length bins.",
     3.25, [1, 1.25, 1.5, 2, 2.5, 3])
]):
    y = 92+j*202
    svg.text(20, y, title, 15, g.INK, weight="bold")
    svg.text(20, y+22, subtitle)
    for col, label in ((20, "Reader"), (96, "Detections"), (704, "Odds ratio [95% interval]")):
        svg.text(col, y+51, label, 11, g.INK, weight="bold")

    def x(v):
        return 222+449*log10(v)/log10(limit)

    for tick in ticks:
        svg.line(x(tick), y+61, x(tick), y+142, g.INK_SOFT if tick == 1 else g.GRID)
        svg.text(x(tick), y+51, str(tick), 11, g.INK, "middle")
    for i in range(2):
        k = 2*j+i
        reader = gates[k][1]
        v, lo, hi = map(float, records[k][8:11])
        if not 1 < lo <= v <= hi < limit:
            raise ValueError("scale")
        color, pos = g.SERIES[j], y+83+i*38
        svg.text(20, pos+4, reader, 13, g.INK, weight="bold")
        svg.text(104, pos+4, gates[k][2]+"/20", 12, g.INK, tabular=True)
        svg.line(x(lo), pos, x(hi), pos, color, 2)
        for end in (lo, hi):
            svg.line(x(end), pos-5, x(end), pos+5, color, 2)
        g.marker(svg, ("circle", "diamond")[i], x(v), pos, color, f"{reader} · {v:.3f} [{lo:.3f}, {hi:.3f}]")
        svg.text(704, pos+4, f"{v:.2f}  [{lo:.2f}, {hi:.2f}]", 12, g.INK, tabular=True)
    svg.text(446, y+161, "Adjusted odds ratio · logarithmic scale", 12, g.INK, "middle")
height = g.footnote(svg, ["t756_section.py · seed 756", "gate.md · tables.md"], g.host_specs(),
                    ["Scales and outcomes differ. Pooling retains page clusters but leaves page differences uncontrolled."],
                    484, "https://github.com/nmoinvaz/voynich-log")
result = svg.finish(height)
if len(ET.fromstring(result).findall(".//{*}title")) != 4:
    raise ValueError("missing estimate")
(out / "t756.svg").write_text(result)
