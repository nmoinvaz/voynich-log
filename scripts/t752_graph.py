"""Show the seven-pair O/E under T658's within-paragraph null for the five readings. Reads results/t752/score_*.json and gate_*.json."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t752"
names = ["ZL3b", "IT2a", "GC2a", "FG2a", "CD2a"]
refs = {"ZL3b", "IT2a", "GC2a"}
sc = {n: json.loads((out / f"score_{n}.json").read_text()) for n in names}
gt = {n: json.loads((out / f"gate_{n}.json").read_text()) for n in names}
point = sc["ZL3b"]["oe"]
xmin = max(0, int(min(s["lo"] for s in sc.values()) * 10) / 10 - .2)
xmax = int(max(s["hi"] for s in sc.values()) * 10) / 10 + .3
svg = g.Svg(855)
svg.text(18, 26, "Opening pairs on T658's footing", 18, g.INK, weight="bold")
svg.text(18, 50, "Seven-pair total over paragraph lines, observed over within-paragraph expectation. Bars: 95% page bootstrap.")
g.legend(svg, 815, 76, [("EVA readings (reference)", g.SERIES[0]), ("Native alphabets (tested)", g.SERIES[1])])
box = (150, 106, 595, 230)
x, y = g.axes(svg, *box, (xmin, xmax), (.5, 5.5), "Observed over expected seven-pair total", "Reading", xfmt=lambda v: f"{v:g}", yfmt=lambda v: " " * 13)
svg.line(x(1), 106, x(1), 336, g.INK_SOFT, 1.5)
svg.text(x(1), 95, "Chance", 11, g.INK, "middle")
svg.line(x(point), 106, x(point), 336, g.SERIES[-1], 1.5)
svg.text(x(point), 95, f"ZL3b {point:.2f}", 11, g.INK, "middle")
g.better_hint(svg, *box, "axis", label="stronger tie")
print("| Reading | Observed | Expected | O/E | Low | High | p | Gate |\n|---|---:|---:|---:|---:|---:|---:|---|")
for i, n in enumerate(names):
    s = sc[n]
    color = g.SERIES[0 if n in refs else 1]
    cy = y(5 - i)
    ok = gt[n]["testable"]
    print(f"| {n} | {s['total']} | {s['expected']:.1f} | {s['oe']:.3f} | {s['lo']:.3f} | {s['hi']:.3f} | {s['p']:.4f} | {gt[n]['detected']}/20 {'testable' if ok else 'untestable'} |")
    svg.text(140, cy + 4, n + (" · ref" if n in refs else "") + ("" if ok else " · untestable"), 12, g.INK, "end")
    svg.line(x(s["lo"]), cy, x(s["hi"]), cy, color, 2)
    for v in (s["lo"], s["hi"]):
        svg.line(x(v), cy - 5, x(v), cy + 5, color, 2)
    g.marker(svg, "circle", x(s["oe"]), cy, color, f"{n} · {s['oe']:.3f} [{s['lo']:.3f}, {s['hi']:.3f}]")
    svg.text(x(s["hi"]) + 10, cy + 4, f"{s['oe']:.2f}", 12, g.INK, tabular=True)
warn = ["Readings that detect the 1.37 plant in under 16 of 20 trials are untestable and are not judged."] if not all(gt[n]["testable"] for n in names) else []
height = g.footnote(svg, ["ZL3b, IT2a, GC2a, FG2a, CD2a · T442b map for native alphabets", "t752_pairs.py · seed 752"], g.host_specs(),
                    warn, 366, "https://github.com/nmoinvaz/voynich-log")
(out / "t752.svg").write_text(svg.finish(height))
