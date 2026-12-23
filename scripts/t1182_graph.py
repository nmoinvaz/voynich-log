"""T777: s on every planted copy, under each model."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t1182/replay"
gates = {n: json.loads((out / f"gate_{n}.json").read_text()) for n in ("ZL3b", "IT2a")}
TRUTHS = (("forward only", g.SERIES[0], "circle"), ("both ends", g.SERIES[3], "square"))
rows = [(n, need, gates[n]["needs"][need]) for n in gates for need in ("1", "5")]

svg = g.Svg(855)
svg.text(18, 26, "Planted copies of the two models cannot be told apart", 18, g.INK, weight="bold")
svg.text(18, 50, "s measured on 20 copies of first-line endings planted under each model. The truth is 0 or 1.")
g.legend(svg, 815, 76, [("forward only planted", TRUTHS[0][1]), ("both ends planted", TRUTHS[1][1])])
svg.text(815, 96, "circle forward only · square both ends", 11, anchor="end")
box = (230, 110, 570, 340)
x, y = g.axes(svg, *box, (-8, 8), (0, len(rows)), "s, share of the predicted shift seen", "reading",
              xfmt=lambda v: f"{v:.0f}", yfmt=lambda v: "")
for truth in (0, 1):
    svg.line(x(truth), box[1], x(truth), box[1] + box[3], g.INK_SOFT, 1)
print("| Reading | Body seen | Planted | Mean s | Min s | Max s |\n|---|---|---|---|---|---|")
for i, (name, need, gate) in enumerate(rows):
    yy = y(len(rows) - .5 - i)
    svg.text(box[0] - 36, yy - 2, f"{name}, body {need}+", 12, g.INK, anchor="end")
    svg.text(box[0] - 36, yy + 13, f"{gate['units']} pairs", 11, anchor="end")
    for j, (truth, color, shape) in enumerate(TRUTHS):
        values = [r["s"]["s"] for r in gate["plants"][truth]]
        yj = yy + (j - .5) * 26
        for k, value in enumerate(values):
            g.marker(svg, shape, x(value), yj + (k % 3 - 1) * 5, color, f"{name} body {need}+ · {truth} · s {value:+.2f}")
        print(f"| {name} | {need} | {truth} | {sum(values) / len(values):+.2f} | {min(values):+.2f} | {max(values):+.2f} |")
low = min(rows[0][2]["plants"]["forward only"], key=lambda r: r["s"]["s"])["s"]["s"]
g.callout(svg, x(low), y(len(rows) - .5) - 13, f"forward only planted, s {low:+.1f}", dx=24, dy=-21)
worst = max(v for _, _, gate in rows for v in gate["told"].values())
svg.text(18, 510, f"Untestable: at most {worst} of 20 copies were told apart in any row; 16 are needed under both models.",
         12, g.INK)
height = g.footnote(svg, ["ZL3b-n · IT2a-n", "t777_junction.py · seed 777"], g.host_specs(),
                    ["IT2a reads the same pages as ZL3b, so it is not a second sample."], 526,
                    "https://github.com/nmoinvaz/voynich-log")
(out / "t777.svg").write_text(svg.finish(height))
