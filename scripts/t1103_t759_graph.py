"""T759: observed over expected seven-pair total for line-final words, with page-bootstrap intervals."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t1103/replay"
score = {n: json.loads((out / f"score_{n}.json").read_text()) for n in ("ZL3b", "IT2a")}
rows = (("primary", "Last words, first glyphs"), ("lastglyph", "Last glyphs"), ("near", "Lengths within one word"), ("far", "Lengths further apart"))
svg = g.Svg(855)
svg.text(18, 26, "Line-final words do not pair with the line-final word above", 18, g.INK, weight="bold")
svg.text(18, 50, "Seven-pair total, observed over expected under a page exchange, with a 95% page-bootstrap interval. Only the top row decides.")
g.legend(svg, 815, 76, [("ZL3b-n", g.SERIES[0]), ("IT2a-n", g.SERIES[3])])
box = (240, 100, 560, 260)
x, y = g.axes(svg, *box, (0.6, 1.4), (0, 4), "Observed over expected", "units", xfmt=lambda v: f"{v:.1f}", yfmt=lambda v: "")
for v, c in ((1.0, g.INK), (1.2, g.SERIES[9])):
    svg.line(x(v), box[1], x(v), box[1]+box[3], c, 1)
print("| Units | Reading | O | E | O/E | Interval | p |\n|---|---|---|---|---|---|---|")
for i, (k, name) in enumerate(rows):
    yy = y(3.5-i)
    svg.text(box[0]-30, yy+4, name, 12, g.INK, anchor="end")
    for j, (n, color, shape) in enumerate((("ZL3b", g.SERIES[0], "circle"), ("IT2a", g.SERIES[3], "square"))):
        s = score[n][k]
        yj = yy+(j-0.5)*16
        svg.line(x(max(.6, s["lo"])), yj, x(min(1.4, s["hi"])), yj, color, 2)
        g.marker(svg, shape, x(s["oe"]), yj, color, f"{n} {name} · {s['total']} of {s['expected']:.1f} · O/E {s['oe']:.2f} ({s['lo']:.2f} to {s['hi']:.2f}) · p {s['p']:.4f}")
        print(f"| {name} | {n} | {s['total']} | {s['expected']:.1f} | {s['oe']:.2f} | {s['lo']:.2f} to {s['hi']:.2f} | {s['p']:.4f} |")
g.callout(svg, x(score["ZL3b"]["primary"]["oe"]), y(3.5)-8, "Verdict: do not pair", dx=60, dy=-30)
svg.text(18, 424, "Lines at 1.0 (chance) and 1.2 (the bound for calling no pairing). Beside rows are post hoc and not gated.", 12, g.INK)
height = g.footnote(svg, ["ZL3b-n · IT2a-n", "t759_ends.py · seed 759"], g.host_specs(),
                    ["Beside rows are not gated, and the length split was chosen in the plan, not tuned."],
                    440, "https://github.com/nmoinvaz/voynich-log")
(out / "t759.svg").write_text(svg.finish(height))
