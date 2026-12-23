"""Show the power gate and unadjusted older joins when adjusted odds are unbounded."""
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

root = Path(__file__).resolve().parents[1] / "results/t1220/replay"


def rows(filename, title):
    text = (root / filename).read_text().split("## "+title+"\n\n")[1].split("\n\n")[0]
    return [[s.strip() for s in line.split("|")[1:-1]] for line in text.splitlines()[2:]]


gate = rows("gate.md", "Power check")
values = rows("tables.md", "Older joins")
if len(gate) != 2 or len(values) != 8 or any(row[-1] != "fail" for row in gate):
    raise ValueError("check plot labels")
svg = g.Svg(1000)
svg.text(18, 27, "The older readings failed the power check", 19, g.INK, weight="bold")
svg.text(18, 51, "We planted twice the odds of an older join at doubly marked gaps. Each reading needed 16 detections in 20 trials.")
for i, (name, detected, required, _) in enumerate(gate):
    y = 82+33*i
    svg.text(18, y+4, name, 13, g.INK, weight="bold")
    for j in range(20):
        color = g.SERIES[i] if j < int(detected) else g.GRID
        svg.add(f'<rect x="{150+33*j}" y="{y-9}" width="29" height="18" rx="2" fill="{color}"/>')
    svg.text(837, y+4, f"{detected} / 20 detected", 13, g.INK, weight="bold")
cut = 150+33*int(required)-2
svg.line(cut, 65, cut, 131, g.INK, 1.5)
svg.text(cut, 146, "Required", 11, g.INK, "middle")
svg.line(18, 165, 981, 165, g.GRID)
svg.text(18, 194, "How often did the older reading join the pieces?", 16, g.INK, weight="bold")
svg.text(18, 217, "Descriptive only. Each row compares raw join rates at marked gaps and gaps with two periods, before adjustment.")
labels = {"Both": "Both", "ZL-only": "ZL only", "GC-only": "GC only", "o-gallows": "Both · o + gallows"}
for x, label in ((18, "Marked by"), (167, "Reader"), (693, "Marked"), (835, "Two periods")):
    svg.text(x, 247, label, 12, g.INK, weight="bold")
for tick in (0, 25, 50, 75, 100):
    x = 252+4*tick
    svg.text(x, 247, str(tick)+"%", 11, g.INK, "middle")
    svg.line(x, 256, x, 535, g.GRID)
for i, (reader, group, a, m, rate, b, n, ref, *_) in enumerate(values):
    k = i % 2
    y = 274 + (i//2)*72 + k*28
    if not k:
        svg.text(18, y+18, labels[group], 13, g.INK, weight="bold" if i == 0 else "normal")
        if i:
            svg.line(18, y-22, 981, y-22, g.GRID)
    svg.text(167, y+4, reader, 12, g.INK)
    x1, x2 = (252+400*float(v) for v in (ref, rate))
    svg.line(x1, y, x2, y, g.INK_SOFT, 1.5)
    for marker, x, color, text, column, count, denom in [
        ("circle", x2, g.SERIES[k], rate, 693, a, m),
        ("diamond", x1, g.SERIES[-1], ref, 835, b, n),
    ]:
        label = f"{100*float(text):.1f}% ({count}/{denom})"
        g.marker(svg, marker, x, y, color, f"{reader} · {label}")
        g.marker(svg, marker, column-13, y, color, label)
        svg.text(column, y+4, label, 11, g.INK, tabular=True)
svg.text(18, 557, "The last pair of rows restricts both groups to o before a gallows. At most two pages inform each adjusted comparison there.")
height = g.footnote(svg, ["T755 · FG2a, CD2a, ZL3b and GC2a", "t755_old.py · seed 755"], None,
                    ["Few page and glyph strata inform the adjusted odds ratios. Some denominators vanish."],
                    575, "https://github.com/nmoinvaz/voynich-log")
plot = svg.finish(height)
if len(ET.fromstring(plot).findall(".//{*}title")) != 4*len(values):
    raise ValueError("missing comparison")
(root / "t755.svg").write_text(plot)
