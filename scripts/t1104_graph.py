"""T765: excess length correlation of a line's first word with the first word above, with page-bootstrap intervals."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t1104/replay"
score = {n: json.loads((out / f"score_{n}.json").read_text()) for n in ("ZL3b", "IT2a")}
rows = [(f"{s} · {name}", s, key) for key, name in (("class", "main test"), ("written", "as written"),
                                                    ("class2", "two classes held"), ("page", "page held only"))
        for s in "AB"]
LO, HI = -.15, .10
svg = g.Svg(855)
svg.text(18, 26, "Does a line's first word match the length of the first word above?", 18, g.INK, weight="bold")
svg.text(18, 50, "Spearman of the two lengths minus its mean under the exchange, with a 95% page-bootstrap interval.")
g.legend(svg, 815, 76, [("ZL3b-n", g.SERIES[0]), ("IT2a-n", g.SERIES[3])])
box = (240, 100, 560, 360)
x, y = g.axes(svg, *box, (LO, HI), (0, len(rows)), "excess correlation (Spearman)", "section and test",
              xfmt=lambda v: f"{round(v, 2) + 0:+.2f}", yfmt=lambda v: "")
for v in (0, .05):
    svg.line(x(v), box[1], x(v), box[1] + box[3], g.INK, 1)
svg.text(x(0) - 4, box[1] - 6, "none", 11, g.INK, anchor="end")
svg.text(x(.05) + 4, box[1] - 6, "planted +.05", 11, g.INK)
print("| Test | Reading | Excess | Interval | p |\n|---|---|---|---|---|")
for i, (label, s, key) in enumerate(rows):
    yy = y(len(rows) - .5 - i)
    svg.text(box[0] - 42, yy + 4, label, 12, g.INK, anchor="end")
    for j, (n, color, shape) in enumerate((("ZL3b", g.SERIES[0], "circle"), ("IT2a", g.SERIES[3], "square"))):
        v = score[n][s][key]
        lo, hi = v["interval"]
        yj = yy + (j - .5) * 14
        svg.line(x(max(LO, lo)), yj, x(min(HI, hi)), yj, color, 2)
        g.marker(svg, shape, x(v["excess"]), yj, color,
                 f"{n} {label} · excess {v['excess']:+.3f} ({lo:+.3f} to {hi:+.3f}) · p {v['p']:.4f}")
        print(f"| {label} | {n} | {v['excess']:+.3f} | {lo:+.3f} to {hi:+.3f} | {v['p']:.4f} |")
g.callout(svg, x(score["ZL3b"]["B"]["class"]["excess"]), y(len(rows) - 1.5) - 7, "ZL: first glyph only", dx=-110, dy=30)
svg.text(18, 524, "Main test: openers exchanged within page and first-glyph class. p is one-sided, for more alike than that.",
         12, g.INK)
height = g.footnote(svg, ["ZL3b-n · IT2a-n", "t765_len.py · seed 765"], g.host_specs(),
                    ["The beside tests have no verdict and are not corrected for their number."],
                    540, "https://github.com/nmoinvaz/voynich-log")
(out / "t765.svg").write_text(svg.finish(height))
