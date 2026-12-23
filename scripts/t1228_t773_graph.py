"""T773: reuse O/E of the line above minus the line two above (d1) and minus the same line (d2), per cell with its 95% interval."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t1228/replay"
score = {n: json.loads((out / f"score_{n}.json").read_text()) for n in ("ZL3b", "IT2a")}
gate = {n: json.loads((out / f"gate_{n}.json").read_text()) for n in ("ZL3b", "IT2a")}
cells = [("ZL3b", "B"), ("IT2a", "B"), ("ZL3b", "A"), ("IT2a", "A")]
LO, HI = -.6, .6
svg = g.Svg(855)
svg.text(18, 26, "Line-above reuse against the same line and the line two above, at matched distance", 18, g.INK, weight="bold")
svg.text(18, 50, "Line-above reuse O/E minus the other class, mean over D bins, 95% page-bootstrap interval. Right of 0: above reuses more.")
g.legend(svg, 835, 76, [("Observed", g.SERIES[0]), ("Line plant", g.SERIES[9]), ("All-class plant", g.SERIES[3])])
rowh, top = 40, 100
rows = [(n, s, k) for n, s in cells for k in ("d1", "d2")]
box = (190, top, 520, rowh * len(rows) + 20)
x, y = g.axes(svg, *box, (LO, HI), (0, len(rows)), "Reuse O/E, line above minus comparison class", "comparison class", xfmt=lambda v: f"{v:+.1f}", yfmt=lambda v: "")
svg.line(x(0), box[1], x(0), box[1] + box[3], g.INK, 1)
print("| Cell | Comparison | Line above O/E | Comparison O/E | Difference | Interval | Gate line/all | Call |\n|---|---|---|---|---|---|---|---|")
for i, (n, s, k) in enumerate(rows):
    r, gt = score[n][s], gate[n][s]
    yy = top + 10 + i * rowh + rowh / 2
    other = "two above" if k == "d1" else "same line"
    oe_o = r["pooled"][2 if k == "d1" else 0]["oe"]
    if k == "d1":
        svg.text(18, yy - 2, f"{n} {s}", 12, g.INK)
        svg.text(18, yy + 12, r["call"], 11, g.INK_SOFT)
    svg.text(box[0] - 34, yy + 4, "vs " + other, 10, g.INK_SOFT, anchor="end")
    lo, hi = r[k + "_ci"]
    svg.line(x(lo), yy, x(hi), yy, g.SERIES[0], 2)
    g.marker(svg, "circle", x(r[k]), yy, g.SERIES[0], f"{n} {s} · above minus {other} {r[k]:+.3f} ({lo:+.3f} to {hi:+.3f}), above {r['pooled'][1]['oe']:.3f}, {other} {oe_o:.3f}")
    g.marker(svg, "diamond", x(gt["line"]["mean_" + k]), yy - 9, g.SERIES[9], f"{n} {s} · line plant of 1.30, mean {gt['line']['mean_' + k]:+.3f}, line effect {gt['line']['calls']['line effect']} of 20")
    g.marker(svg, "triangle", x(gt["all"]["mean_" + k]), yy + 9, g.SERIES[3], f"{n} {s} · all-class plant of 1.30, mean {gt['all']['mean_' + k]:+.3f}, distance {gt['all']['calls']['distance']} of 20")
    print(f"| {n} {s} | {other} | {r['pooled'][1]['oe']:.3f} | {oe_o:.3f} | {r[k]:+.3f} | {lo:+.3f} to {hi:+.3f} | {gt['line']['calls']['line effect']}/{gt['all']['calls']['distance']} | {r['call']} |")
base = top + box[3] + 52
svg.text(18, base, "ZL3b B decides. It passed both gates (17 and 17 of 20) and both intervals include 0: distance. d1 is +0.26 with its lower end at -0.01.", 12, g.INK)
height = g.footnote(svg, ["ZL3b-n · IT2a-n", "t773_distance.py · seed 773"], g.host_specs(),
                    ["Exploratory. Gates plant a line-above O/E of 1.30 on line-above pairs only (diamond) or on every class alike (triangle); IT2a A failed gate (a)."],
                    base + 16, "https://github.com/nmoinvaz/voynich-log")
(out / "t773.svg").write_text(svg.finish(height))
