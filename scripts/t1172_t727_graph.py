"""Show paired gap edits and line selection for paragraph ends in B."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t1172/replay"
values = {}
groups = ["Paired · Split", "Paired · Joined", "Rest · Marked lines", "Rest · Unmarked lines"]
for line in (out / "tables.md").read_text().splitlines():
    if not line.startswith(("| ZL3b-B | Final |", "| GC2a-B | Final |")):
        continue
    fields = [s.strip() for s in line.split("|")[1:-1]]
    for i, start in {16: [(0, 7), (1, 10)], 15: [(2, 8), (3, 12)]}.get(len(fields), []):
        values[i, fields[0][:-2]] = tuple(map(float, fields[start:start+3]))
if len(values) != 8:
    raise ValueError("missing contrast")
svg = g.Svg(855)
svg.text(18, 26, "B paragraph ends · changing spaces and selecting lines", 18, g.INK, weight="bold")
svg.text(18, 50, "The first two rows change word boundaries on paired lines. The last two divide the T723 complement by uncertainty.")
g.legend(svg, 815, 76, [("ZL3b", g.SERIES[0]), ("GC2a", g.SERIES[1])])
box = (222, 105, 534, 282)
x, y = g.axes(svg, *box, (-.3, .7), (.5, 4.5), "Last-word excess D in full-section word length SDs",
              "Line sample", xfmt=lambda v: f"{v:g}", yfmt=lambda v: " "*25)
svg.line(x(0), 105, x(0), 387, g.INK_SOFT, 1.5)
svg.text(x(0), 93, "No excess", 11, g.INK, "middle")
g.better_hint(svg, *box, "axis", label="longer")
print("| Sample | Reading | D | Low | High |\n|---|---|---:|---:|---:|")
for i, name in enumerate(groups):
    svg.text(211, y(4-i)+4, name, 12, g.INK, "end")
    for j, reading in enumerate(("ZL3b", "GC2a")):
        value, lo, hi = values[i, reading]
        print(f"| {name} | {reading} | {value} | {lo} | {hi} |")
        cy, color = y(4-i) + 11*(2*j-1), g.SERIES[j]
        svg.line(x(lo), cy, x(hi), cy, color, 2)
        for v in (lo, hi):
            svg.line(x(v), cy-5, x(v), cy+5, color, 2)
        g.marker(svg, "circle", x(value), cy, color, f"{name} · {reading} {value:+.3f} [{lo:.3f}, {hi:.3f}]")
        if i == 2 and j == 0:
            g.callout(svg, x(value), cy, f"{value:+.3f}", dx=84, dy=-14)
        else:
            svg.text(x(hi)+10, cy+4, f"{value:+.3f}", 12, g.INK, tabular=True)
height = g.footnote(svg, ["ZL3b-n · GC2a-n", "t727_joins.py · seed 727"], g.host_specs(),
                    ["95% page intervals. Marked means any reader flags an uncertain space anywhere on the line. Samples differ by reading."],
                    443, "https://github.com/nmoinvaz/voynich-log")
(out / "t727.svg").write_text(svg.finish(height))
