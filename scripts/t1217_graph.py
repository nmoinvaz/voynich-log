"""Plot shared marks relative to within-line exchange."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t1217/replay"
values = {}
groups = ("All", "A", "B")
source = (out / "tables.md").read_text().split("## Overlap")[1].split("## IT2a")[0]
for line in source.splitlines():
    fields = [s.strip() for s in line.split("|")[1:-1]]
    if fields and fields[0] in ('Shared', 'Identical'):
        values[fields[1], fields[0]] = tuple(map(float, fields[12:15]))
if len(values) != 6:
    raise ValueError("expected three groups in two samples")
svg = g.Svg(855)
svg.text(18, 26, "How often do ZL and GC2a flag the same gap?", 18, g.INK, weight="bold")
svg.text(18, 50, "Descriptive only. The power check recovered 13 of 20 planted effects, below the required 16.")
g.legend(svg, 815, 76, [("Shared gaps", g.SERIES[0]), ("Identical divisions", g.SERIES[1])])
box = (162, 106, 595, 375)
x, y = g.axes(svg, *box, (0, 5.8), (.5, 3.5), "Joint marks / expected joint marks under within-line exchange", "Sample",
              xfmt=lambda v: f"{v:.1f}", yfmt=lambda v: " "*15)
svg.line(x(1), 106, x(1), 481, g.INK_SOFT, 1.5)
svg.text(x(1), 95, "Expected", 11, g.INK, "middle")
g.better_hint(svg, *box, "axis", label="more overlap")
print("| Group | Sample | Ratio | Low | High |\n|---|---|---:|---:|---:|")
for i, name in enumerate(groups):
    label = "Section "+name if i else "All pages"
    svg.text(152, y(3-i)+4, label, 12, g.INK, "end")
    for j, reader in enumerate(("Shared", "Identical")):
        value, lo, hi = values[name, reader]
        print(f"| {name} | {reader} | {value} | {lo} | {hi} |")
        cy, color = y(3-i) + 17*(2*j-1), g.SERIES[j]
        svg.line(x(lo), cy, x(hi), cy, color, 2)
        for v in (lo, hi):
            svg.line(x(v), cy-5, x(v), cy+5, color, 2)
        g.marker(svg, "circle", x(value), cy, color, f"{label} · {reader} {value:.3f} [{lo:.3f}, {hi:.3f}]")
        if i == 0 and not j:
            g.callout(svg, x(value), cy, f"{value:.3f}", dx=90, dy=-10)
        else:
            svg.text(x(hi)+10, cy+4, f"{value:.3f}", 12, g.INK, tabular=True)
height = g.footnote(svg, ["ZL3b-n · GC2a-n", "t744_shared.py · seed 744"], g.host_specs(),
                    ["Bars show 95% page bootstrap intervals. Both readers mark at least one shared gap on each line."],
                    536, "https://github.com/nmoinvaz/voynich-log")
(out / "t744.svg").write_text(svg.finish(height))
