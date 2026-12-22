"""T747: gate detection of planted odds 1.5 on full final lines, by reading and sample."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t747"
names = {"ZL": "ZL3b", "IT": "IT2a"}
rows = []
for kind, glob, label in (("gate", "gate_*_*.json", "page and word count"), ("gatex", "gatex_*_*.json", "page only, exploratory")):
    for p in sorted(out.glob(glob), key=lambda p: (p.stem.split("_")[2] != "B", p.stem.split("_")[2], p.stem.split("_")[1] != "ZL")):
        v = json.loads(p.read_text())
        rows.append((f"{names[v['reading']]} {v['sample']} · {label}", v["detected"], v["false_alarms"]))
svg = g.Svg(855)
svg.text(18, 26, "Can the test see crowded endings on full final lines?", 18, g.INK, weight="bold")
svg.text(18, 50, "Planted copies of each sample, odds 1.5, lower end of the interval above 1. The rule needs 16 of 20.")
g.legend(svg, 815, 76, [("Planted odds 1.5", g.SERIES[0]), ("No plant", g.SERIES[1])])
box = (270, 106, 500, 40 * len(rows) + 20)
x, y = g.axes(svg, *box, (0, 20), (.5, len(rows) + .5), "Copies detected of 20", "Sample",
              xfmt=lambda v: f"{v:.0f}", yfmt=lambda v: " " * 15)
svg.line(x(16), box[1], x(16), box[1] + box[3], g.INK_SOFT, 1.5)
svg.text(x(16), box[1] - 8, "Needed: 16", 11, g.INK, "middle")
print("| Sample | Planted | No plant |\n|---|---:|---:|")
for i, (label, hit, fp) in enumerate(rows):
    cy = y(len(rows) - i)
    svg.text(262, cy + 4, label, 12, g.INK, "end")
    for j, (val, what) in enumerate(((hit, "planted"), (fp, "no plant"))):
        yy = cy + 8 * (2 * j - 1)
        g.marker(svg, "circle", x(val), yy, g.SERIES[j], f"{label} · {what}: {val} of 20")
        svg.text(x(val) + 10, yy + 4, str(val), 12, g.INK, tabular=True)
    print(f"| {label} | {hit} | {fp} |")
height = g.footnote(svg, ["ZL3b-n · IT2a-n", "t747_final.py · seed 747"], g.host_specs(),
                    ["Every cell falls short of 16: the observed odds were not computed."],
                    box[1] + box[3] + 60, "https://github.com/nmoinvaz/voynich-log")
(out / "t747.svg").write_text(svg.finish(height))
