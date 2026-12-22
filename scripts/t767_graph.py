"""T767: seven-pair O/E for two upper candidates above line 2's opener, with page-bootstrap intervals."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t767"
score = {n: json.loads((out / f"score_{n}.json").read_text()) for n in ("ZL3b", "IT2a")}
gate = {n: json.loads((out / f"gate_{n}.json").read_text()) for n in score}
rows = [(c, key, f"({c}) {name} · {group}") for c, name in (("a", "second word"), ("b", "after gallows"))
        for key, group in (("all", "A and B"), ("A", "A"), ("B", "B"))]
LO, HI = .6, 2.1
svg = g.Svg(855)
svg.text(18, 26, "Does line 2's opener pair with the text after the gallows head?", 18, g.INK, weight="bold")
svg.text(18, 50, "Seven-pair count over its page-exchange expectation, with a 95% page-bootstrap interval.")
g.legend(svg, 815, 76, [("ZL3b-n", g.SERIES[0]), ("IT2a-n", g.SERIES[3])])
box = (240, 100, 560, 320)
x, y = g.axes(svg, *box, (LO, HI), (0, len(rows)), "observed / expected (seven pairs)", "upper candidate and language",
              xfmt=lambda v: f"{v:.1f}", yfmt=lambda v: "")
for v in (1, 1.37):
    svg.line(x(v), box[1], x(v), box[1] + box[3], g.INK, 1)
svg.text(x(1) - 4, box[1] - 6, "chance", 11, g.INK, anchor="end")
svg.text(x(1.37) + 4, box[1] - 6, "planted 1.37", 11, g.INK)
svg.line(box[0], y(3), box[0] + box[2], y(3), g.INK, 1)
print("| Candidate | Reading | O/E | Interval | p |\n|---|---|---|---|---|")
for i, (c, key, label) in enumerate(rows):
    yy = y(len(rows) - .5 - i)
    svg.text(box[0] - 36, yy + 4, label, 12, g.INK, anchor="end")
    for j, (n, color, shape) in enumerate((("ZL3b", g.SERIES[0], "circle"), ("IT2a", g.SERIES[3], "square"))):
        v = score[n]["candidates"][c][key]
        lo, hi = v["interval"]
        yj = yy + (j - .5) * 14
        svg.line(x(max(LO, lo)), yj, x(min(HI, hi)), yj, color, 2)
        g.marker(svg, shape, x(v["ratio"]), yj, color,
                 f"{n} {label} · O/E {v['ratio']:.2f} ({lo:.2f} to {hi:.2f}) · {v['observed']} of {v['expected']:.1f} · p {v['p']:.4f}")
        print(f"| {label} | {n} | {v['ratio']:.2f} | {lo:.2f} to {hi:.2f} | {v['p']:.4f} |")
for c, i, dy in (("a", 0, 4), ("b", 3, 4)):
    found = {n: gate[n]["candidates"][c]["detected"] for n in gate}
    yy = y(len(rows) - .5 - i)
    svg.text(box[0] + box[2] - 8, yy + dy, f"gate: ZL {found['ZL3b']}, IT {found['IT2a']} of 20", 11, g.INK, anchor="end")
near = score["ZL3b"]["candidates"]["a"]["all"]
g.callout(svg, x(near["ratio"]), y(len(rows) - .5) - 7, f"ZL: p {near['p']:.4f}, gate one short", dx=115, dy=26)
svg.text(18, 484, "A candidate is testable at 16 of 20 planted copies found. ZL3b decides, and both of its candidates fall short.",
         12, g.INK)
height = g.footnote(svg, ["ZL3b-n · IT2a-n", "t767_head.py · seed 767"], g.host_specs(),
                    ["ZL3b is untestable for both candidates. Language rows have no verdict."],
                    500, "https://github.com/nmoinvaz/voynich-log")
(out / "t767.svg").write_text(svg.finish(height))
