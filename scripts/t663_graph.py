"""Draw the registered shuffle test from the text-by-text control table."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

root = Path(__file__).resolve().parents[1] / "results/t663"
control = (root / "tables.md").read_text().split("## Within-line shuffle controls")[1].split("##")[0]
data = []
for line in control.strip().splitlines()[2:]:
    text, pages, count, _, sd, _, _, passed = [s.strip() for s in line.split("|")[1:-1]]
    data.append((text, int(passed), count, sd))
if len(data) != 27 or len({r[0] for r in data}) != 27:
    raise ValueError("incomplete shuffle report")

svg = g.Svg(840)
svg.text(18, 26, "How often shuffled word lengths met the tolerance", 17, g.INK, weight="bold")
svg.text(18, 47, "Each dot counts trials with absolute mean D below 0.02. Every text needed at least 18 of 20.")
g.legend(svg, 818, 73, [("Manuscript", g.SERIES[0]), ("Voynich reading", g.SERIES[1])])
x0, y0, width, height = 104, 94, 610, 27*22
x, y = g.axes(svg, x0, y0, width, height, (0, 20), (.5, 27.5),
              "Shuffles meeting tolerance (out of 20)", "Text or reading",
              xfmt=lambda v: f"{v:g}", yfmt=lambda v: " "*9)
svg.line(x(18), y0, x(18), y0+height, g.INK_SOFT, 1.5)
g.better_hint(svg, x0, y0, width, height, "axis", label="more passes")
print("| Text | Passes | Lines | Null SD |\n|---|---:|---:|---:|")
for i, (text, n, count, sd) in enumerate(data):
    cy = y(27-i)
    color = g.SERIES[int("-" in text)]
    svg.text(x0-9, cy+4, text, 11, g.INK, "end", tabular=True)
    svg.line(x0, cy, x(n), cy, color, 2)
    g.marker(svg, "circle", x(n), cy, color, f"{text} · {n}/20 · {count} lines · null SD {sd}")
    if n >= 18:
        g.callout(svg, x(n), cy, f"{n}/20 passed", dx=24, dy=0)
    else:
        svg.text(x(n)+11, cy+4, str(n), 11, g.INK, tabular=True)
    print(f"| {text} | {n} | {count} | {sd} |")
h = g.footnote(svg, ["T652 panel, ZL3b, IT2a and GC2a", "t663_length.py · Random(663)"], g.host_specs(),
               ["Control data only. No observed word-length contrasts were computed."],
               y0+height+55, "https://github.com/nmoinvaz/voynich-log")
(root / "t663.svg").write_text(svg.finish(h))
