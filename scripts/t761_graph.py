"""T761: observed over expected per line-length-difference bin, with page-bootstrap intervals."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t761"
score = {n: json.loads((out / f"score_{n}_glyph.json").read_text()) for n in ("ZL3b", "IT2a")}
names = ["0 to 2", "3 to 5", "6 to 9", "10 to 14", "15 or more"]
svg = g.Svg(855)
svg.text(18, 26, "The line-end tie by how far apart the two line ends sit", 18, g.INK, weight="bold")
svg.text(18, 50, "Seven-pair total per bin of glyph-count difference, observed over expected, with a 95% page-bootstrap interval.")
g.legend(svg, 815, 76, [("ZL3b-n", g.SERIES[0]), ("IT2a-n", g.SERIES[3])])
box = (240, 100, 560, 260)
x, y = g.axes(svg, *box, (0.2, 1.8), (0, 5), "Observed over expected", "line-length difference (glyphs)", xfmt=lambda v: f"{v:.1f}", yfmt=lambda v: "")
svg.line(x(1.0), box[1], x(1.0), box[1] + box[3], g.INK, 1)
print("| Bin | Reading | O | E | O/E | Interval | p |\n|---|---|---|---|---|---|---|")
for i, name in enumerate(names):
    yy = y(4.5 - i)
    svg.text(box[0] - 42, yy + 4, name, 12, g.INK, anchor="end")
    for j, (n, color, shape) in enumerate((("ZL3b", g.SERIES[0], "circle"), ("IT2a", g.SERIES[3], "square"))):
        b = score[n]["bins"][i]
        yj = yy + (j - 0.5) * 16
        svg.line(x(max(.2, b["lo"])), yj, x(min(1.8, b["hi"])), yj, color, 2)
        g.marker(svg, shape, x(b["oe"]), yj, color, f"{n} {name} · {b['O']} of {b['E']:.1f} · O/E {b['oe']:.2f} ({b['lo']:.2f} to {b['hi']:.2f}) · p {b['p']:.4f}")
        print(f"| {name} | {n} | {b['O']} | {b['E']:.1f} | {b['oe']:.2f} | {b['lo']:.2f} to {b['hi']:.2f} | {b['p']:.4f} |")
g.callout(svg, x(score["ZL3b"]["bins"][1]["oe"]), y(3.5) - 8, "Verdict: mixed (gate failed)", dx=70, dy=-30)
svg.text(18, 424, f"Spearman of bin rank and O/E: ZL3b {score['ZL3b']['rho']:+.2f} (p {score['ZL3b']['p']:.2f}), IT2a {score['IT2a']['rho']:+.2f} (p {score['IT2a']['p']:.2f}). Line at 1.0 (chance).", 12, g.INK)
height = g.footnote(svg, ["ZL3b-n · IT2a-n", "t761_trend.py · seed 761"], g.host_specs(),
                    ["The power gate failed in both readings (6 and 2 of 20), so a missing trend is not evidence of none."],
                    440, "https://github.com/nmoinvaz/voynich-log")
(out / "t761.svg").write_text(svg.finish(height))
