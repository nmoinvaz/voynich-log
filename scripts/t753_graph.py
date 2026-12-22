"""Compare the control detections and the two off-page dictionaries."""
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t753"
svg = g.Svg(896)
svg.text(20, 29, "A third reader’s word list gives similar odds of a doubtful mark", 18, g.INK, weight="bold")
svg.text(20, 52, "The length checks lacked power. Their observed odds were withheld and the overall question remains open.")
g.legend(svg, 863, 82, [("ZL3b", g.SERIES[0]), ("GC2a", g.SERIES[1])])
svg.text(20, 85, "Control detections in 20 copies", 14, g.INK, weight="bold")
gate = (out / "gate.md").read_text().split("## Decisions")[1]
tests = [[s.strip() for s in line.split("|")[1:-1]] for line in gate.splitlines() if line.startswith("| ")][2:]
if [a[0] for a in tests] != ["Length", "IT", "Combined"]:
    raise ValueError("control order")
x = lambda v: 205+v*28
for v in (0, 5, 10, 15, 16, 20):
    svg.line(x(v), 109, x(v), 263, g.INK_SOFT if v == 16 else g.GRID)
    if v != 15:
        svg.text(x(v), 101, "16 required" if v == 16 else str(v), 11, g.INK, "middle")
for i, (name, z, c, needed, status) in enumerate(tests):
    y = 132+52*i
    svg.text(20, y+4, ("Length bins", "IT2a word list", "Both changes")[i], 12, g.INK)
    for k, count in enumerate((z, c)):
        v = int(count)
        at = y-9+18*k
        svg.line(x(0), at, x(v), at, g.SERIES[k], 10)
        svg.text(x(v)+7, at+4, count, 12, g.INK)
    svg.text(875, y+4, status, 11, g.INK, "end")
svg.line(20, 279, 877, 279, g.GRID)
svg.text(20, 307, "Adjusted odds ratio for common versus unseen joins", 14, g.INK, weight="bold")
svg.text(20, 330, "Each comparison holds page and adjacent glyph classes fixed. Bars show 95% whole-page bootstrap intervals.")
scale = lambda v: 150+62*v
for v in range(1, 10):
    svg.line(scale(v), 365, scale(v), 510, g.INK_SOFT if v == 1 else g.GRID)
    svg.text(scale(v), 358, "Equal odds" if v == 1 else str(v), 11, g.INK, "middle")
svg.text(805, 358, "Odds ratio [95% interval]", 11, g.INK, "middle")
for j, (folder, key, label) in enumerate((("t749", "| All |", "Own list · T749"),
                                         ("t753", "| IT | All |", "IT2a list · T753"))):
    rows = [line.split("|") for line in (out.parent / folder / "tables.md").read_text().splitlines()
            if line.startswith(key)][:2]
    svg.text(20, 405+72*j, label, 12, g.INK)
    for k, fields in enumerate(rows):
        value, lo, hi = map(float, fields[-5:-2])
        if not 1 < lo <= value <= hi <= 9:
            raise ValueError("plot range")
        y, color = 387+j*72+k*27, g.SERIES[k]
        svg.line(scale(lo), y, scale(hi), y, color, 2)
        for end in (lo, hi):
            svg.line(scale(end), y-5, scale(end), y+5, color, 2)
        g.marker(svg, ("circle", "diamond")[k], scale(value), y, color,
                 f"{label} · {fields[2+j].strip()} · {value:.3f}")
        svg.text(805, y+4, f"{value:.2f}  [{lo:.2f}, {hi:.2f}]", 12, g.INK, "middle", tabular=True)
height = g.footnote(svg, ["T749 tables", "t753_gaps.py · seed 749"], g.host_specs(),
                    ["The two lists can select different gaps. The intervals describe each estimate separately."],
                    524, "https://github.com/nmoinvaz/voynich-log")
plot = svg.finish(height)
if len(ET.fromstring(plot).findall(".//{*}title")) != 4:
    raise ValueError("missing estimate")
(out / "t753.svg").write_text(plot)
