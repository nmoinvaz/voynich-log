"""T746: long final lines' ratio minus long middle and long first lines' ratio, by reading."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t746"
score = {r: json.loads((out / f"score_{r}.json").read_text()) for r in ("ZL", "GC")}
rows = [(f"{lab}: {name}", s, key) for s, lab in (("All", "All pages"), ("A", "Section A"), ("B", "Section B"))
        for name, key in (("final minus middle", "Final minus middle"), ("final minus first", "Final minus first"))]
svg = g.Svg(855)
svg.text(18, 26, "Long final lines against long middle and long first lines", 18, g.INK, weight="bold")
svg.text(18, 50, "Difference of marks per gap, each over its page-exchange expectation. Paired page intervals.")
g.legend(svg, 815, 76, [("ZL3b", g.SERIES[0]), ("GC2a", g.SERIES[1])])
box = (232, 106, 530, 340)
x, y = g.axes(svg, *box, (-.4, 1.3), (.5, len(rows) + .5), "Final-line ratio minus comparison-line ratio", "Comparison",
              xfmt=lambda v: f"{v:.1f}", yfmt=lambda v: " " * 15)
svg.line(x(0), 106, x(0), 446, g.INK_SOFT, 1.5)
svg.text(x(0), 95, "No difference", 11, g.INK, "middle")
g.better_hint(svg, *box, "axis", label="stronger final excess")
print("| Row | Reader | Difference | Low | High |\n|---|---|---:|---:|---:|")
for i, (label, sample, key) in enumerate(rows):
    svg.text(222, y(len(rows) - i) + 4, label, 12, g.INK, "end")
    for j, reader in enumerate(("ZL", "GC")):
        v, lo, hi = score[reader][sample][key]
        cy, color = y(len(rows) - i) + 10 * (2 * j - 1), g.SERIES[j]
        print(f"| {label} | {reader} | {v:.3f} | {lo:.3f} | {hi:.3f} |")
        svg.line(x(lo), cy, x(hi), cy, color, 2)
        for e in (lo, hi):
            svg.line(x(e), cy - 5, x(e), cy + 5, color, 2)
        g.marker(svg, "circle", x(v), cy, color, f"{label} · {reader} {v:.3f} [{lo:.3f}, {hi:.3f}]")
        if i == 0 and j == 0:
            g.callout(svg, x(v), cy, f"{v:.3f}", dx=60, dy=-10)
        else:
            svg.text(x(hi) + 10, cy + 4, f"{v:.3f}", 12, g.INK, tabular=True)
height = g.footnote(svg, ["ZL3b-n · GC2a-n", "t746_long.py · seed 746"], g.host_specs(),
                    ["Bars show 95% paired page intervals. Only the pooled final minus middle difference decides."],
                    500, "https://github.com/nmoinvaz/voynich-log")
(out / "t746.svg").write_text(svg.finish(height))
