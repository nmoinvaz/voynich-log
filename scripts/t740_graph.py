"""T740: marks per usable gap on paragraph-final lines against page exchange, by reading."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t740"
score = {r: json.loads((out / f"score_{r}.json").read_text()) for r in ("ZL", "GC")}
rows = [("Final lines, all pages", "All|Final"), ("Final lines, section A", "A|Final"), ("Final lines, section B", "B|Final"),
        ("Final, shorter than page median", "All|Final short"), ("Final, at or above median", "All|Final long"),
        ("First lines", "All|First"), ("Middle lines", "All|Middle")]
svg = g.Svg(855)
svg.text(18, 26, "Marks per usable gap on paragraph-final lines", 18, g.INK, weight="bold")
svg.text(18, 50, "Observed marks over the marks expected if each page's marks were exchanged among its usable gaps.")
g.legend(svg, 815, 76, [("ZL3b", g.SERIES[0]), ("GC2a", g.SERIES[1])])
box = (232, 106, 530, 340)
x, y = g.axes(svg, *box, (.6, 1.8), (.5, len(rows) + .5), "Observed / expected marks per gap", "Group",
              xfmt=lambda v: f"{v:.1f}", yfmt=lambda v: " " * 15)
svg.line(x(1), 106, x(1), 446, g.INK_SOFT, 1.5)
svg.text(x(1), 95, "Expected", 11, g.INK, "middle")
g.better_hint(svg, *box, "axis", label="more marks")
print("| Group | Reader | Ratio | Low | High |\n|---|---|---:|---:|---:|")
for i, (label, key) in enumerate(rows):
    svg.text(222, y(len(rows) - i) + 4, label, 12, g.INK, "end")
    for j, reader in enumerate(("ZL", "GC")):
        v = score[reader][key]
        cy, color = y(len(rows) - i) + 10 * (2 * j - 1), g.SERIES[j]
        print(f"| {label} | {reader} | {v['ratio']:.3f} | {v['low']:.3f} | {v['high']:.3f} |")
        svg.line(x(v["low"]), cy, x(v["high"]), cy, color, 2)
        for e in (v["low"], v["high"]):
            svg.line(x(e), cy - 5, x(e), cy + 5, color, 2)
        g.marker(svg, "circle", x(v["ratio"]), cy, color, f"{label} · {reader} {v['ratio']:.3f} [{v['low']:.3f}, {v['high']:.3f}]")
        if i == 0 and j == 0:
            g.callout(svg, x(v["ratio"]), cy, f"{v['ratio']:.3f}", dx=60, dy=-10)
        else:
            svg.text(x(v["high"]) + 10, cy + 4, f"{v['ratio']:.3f}", 12, g.INK, tabular=True)
height = g.footnote(svg, ["ZL3b-n · GC2a-n", "t740_final.py · seed 740"], g.host_specs(),
                    ["Bars show 95% page intervals. Only the pooled final-line ratio decides; the rest are descriptive."],
                    500, "https://github.com/nmoinvaz/voynich-log")
(out / "t740.svg").write_text(svg.finish(height))
