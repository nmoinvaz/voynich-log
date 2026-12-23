"""T754: change in item 2's two halves when every doubtful space is joined, in paired SE units."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t1180/replay"
verdict = json.loads((out / "verdict.json").read_text())
gate = (out / "gate.md").read_text().strip().splitlines()[-1]
rows = verdict["rows"]
svg = g.Svg(855)
svg.text(18, 26, "Joining the doubtful spaces moves item 2 by less than 2 SE", 18, g.INK, weight="bold")
svg.text(18, 50, "Joined minus as read, pooled A and B, in paired jackknife SE. Both halves move toward zero. Guides at ±1 and ±2 SE.")
g.legend(svg, 815, 76, [("ZL3b-n", g.SERIES[0]), ("GC2a", g.SERIES[3])])
box = (90, 100, 700, 220)
x, y = g.axes(svg, *box, (-3, 3), (0, 2), "Change when joined (paired SE)", "half of item 2", xfmt=lambda v: f"{v:+.0f}", yfmt=lambda v: "")
for v in (-2, -1, 1, 2):
    svg.line(x(v), box[1], x(v), box[1]+box[3], g.SERIES[9], 1)
svg.line(x(0), box[1], x(0), box[1]+box[3], g.INK, 1)
print("| Reading | Half | Change | SE | Change/SE |\n|---|---|---|---|---|")
for i, (half, name) in enumerate((("mi_z", "Junction information (mi_z)"), ("same_z", "Same-glyph avoidance (same_z)"))):
    yy = y(1.5-i)
    svg.text(box[0]+10, yy-22, name, 12, g.INK)
    for j, (r, color, shape) in enumerate((("ZL", g.SERIES[0], "circle"), ("GC2a", g.SERIES[3], "square"))):
        c = rows[r][half]
        z = c["change"]/c["se"]
        g.marker(svg, shape, x(z), yy+(j-0.5)*18, color, f"{r} {half} · {c['read']:+.2f} → {c['joined']:+.2f} · {z:+.2f} SE")
        print(f"| {r} | {half} | {c['change']:+.3f} | {c['se']:.3f} | {z:+.2f} |")
svg.text(18, 400, f"Call: {verdict['verdict']}. {gate}", 12, g.INK)
height = g.footnote(svg, ["ZL3b-n · GC2a (EVA)", "t754_join.py · 20 page blocks"], g.host_specs(),
                    ["Mixed: no half passes the 2 SE shrink test in both readings, and two cells exceed 1 SE."],
                    416, "https://github.com/nmoinvaz/voynich-log")
(out / "t754.svg").write_text(svg.finish(height))
