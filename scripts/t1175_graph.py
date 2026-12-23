"""Plot observed over expected counts of lines with repeated doubtful gaps."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t1175/replay"
values = {}
groups = ("All", "A", "B", "H1", "H2", "H3")
source = (out / "tables.md").read_text().split("## Repeated marks")[1].split("## Same line")[0]
for line in source.splitlines():
    fields = [s.strip() for s in line.split("|")[1:-1]]
    if fields and fields[0] in groups:
        values[fields[0], fields[1]] = tuple(map(float, fields[10:13]))
if len(values) != 12:
    raise ValueError("expected six groups in two readings")
svg = g.Svg(855)
svg.text(18, 26, "Lines with two or more doubtful spaces", 18, g.INK, weight="bold")
svg.text(18, 50, "Both readings show an excess overall. The within-page exchanges hold each line’s number of eligible gaps fixed.")
g.legend(svg, 815, 76, [("ZL3b", g.SERIES[0]), ("GC2a", g.SERIES[1])])
box = (162, 106, 595, 375)
x, y = g.axes(svg, *box, (.8, 1.7), (.5, 6.5), "Observed lines / expected lines under within-page exchange", "Sample",
              xfmt=lambda v: f"{v:.1f}", yfmt=lambda v: " "*15)
svg.line(x(1), 106, x(1), 481, g.INK_SOFT, 1.5)
svg.text(x(1), 95, "Expected", 11, g.INK, "middle")
g.better_hint(svg, *box, "axis", label="more")
print("| Group | Reader | Ratio | Low | High |\n|---|---|---:|---:|---:|")
for i, name in enumerate(groups):
    label = "Hand "+name[1] if name.startswith("H") else "Section "+name if i else "All pages"
    svg.text(152, y(6-i)+4, label, 12, g.INK, "end")
    for j, reader in enumerate(("ZL", "GC")):
        value, lo, hi = values[name, reader]
        print(f"| {name} | {reader} | {value} | {lo} | {hi} |")
        cy, color = y(6-i) + 10*(2*j-1), g.SERIES[j]
        svg.line(x(lo), cy, x(hi), cy, color, 2)
        for v in (lo, hi):
            svg.line(x(v), cy-5, x(v), cy+5, color, 2)
        g.marker(svg, "circle", x(value), cy, color, f"{label} · {reader} {value:.3f} [{lo:.3f}, {hi:.3f}]")
        if i == 0 and not j:
            g.callout(svg, x(value), cy, f"{value:.3f}", dx=73, dy=-10)
        else:
            svg.text(x(hi)+10, cy+4, f"{value:.3f}", 12, g.INK, tabular=True)
height = g.footnote(svg, ["ZL3b-n · GC2a-n", "t735_lines.py · seed 735"], g.host_specs(),
                    ["Bars show 95% page intervals. Only the pooled estimates decide. Sections and hands overlap."],
                    536, "https://github.com/nmoinvaz/voynich-log")
(out / "t735.svg").write_text(svg.finish(height))
