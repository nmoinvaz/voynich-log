"""Show the seven-pair O/E with page-bootstrap intervals for the five readings. Reads results/t742/score.json."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t1215/replay"
sc = json.loads((out / "score.json").read_text())["readings"]
names = ["ZL3b", "IT2a", "GC2a", "FG2a", "CD2a"]
refs = {"ZL3b", "IT2a", "GC2a"}
lo = min(sc[n]["lo"] for n in names)
hi = max(sc[n]["hi"] for n in names)
xmin, xmax = max(0, int(lo * 10) / 10 - .2), int(hi * 10) / 10 + .3
svg = g.Svg(855)
svg.text(18, 26, "Opening pairs in five readings", 18, g.INK, weight="bold")
svg.text(18, 50, "Seven-pair total over continuing paragraph lines, observed over page-exchange expectation. Bars: 95% page bootstrap.")
g.legend(svg, 815, 76, [("EVA readings (reference)", g.SERIES[0]), ("Native alphabets (tested)", g.SERIES[1])])
box = (150, 106, 595, 230)
x, y = g.axes(svg, *box, (xmin, xmax), (.5, 5.5), "Observed over expected seven-pair total", "Reading", xfmt=lambda v: f"{v:g}", yfmt=lambda v: " " * 13)
svg.line(x(1), 106, x(1), 336, g.INK_SOFT, 1.5)
svg.text(x(1), 95, "Chance", 11, g.INK, "middle")
g.better_hint(svg, *box, "axis", label="stronger tie")
print("| Reading | Observed | Expected | O/E | Low | High | p |\n|---|---:|---:|---:|---:|---:|---:|")
for i, n in enumerate(names):
    s = sc[n]
    color = g.SERIES[0 if n in refs else 1]
    cy = y(5 - i)
    label = n + (" · ref" if n in refs else "")
    print(f"| {n} | {s['total']} | {s['expected']:.1f} | {s['oe']:.3f} | {s['lo']:.3f} | {s['hi']:.3f} | {s['p']:.4f} |")
    svg.text(140, cy + 4, label, 12, g.INK, "end")
    svg.line(x(s["lo"]), cy, x(s["hi"]), cy, color, 2)
    for v in (s["lo"], s["hi"]):
        svg.line(x(v), cy - 5, x(v), cy + 5, color, 2)
    g.marker(svg, "circle", x(s["oe"]), cy, color, f"{n} · {s['oe']:.3f} [{s['lo']:.3f}, {s['hi']:.3f}]")
    svg.text(x(s["hi"]) + 10, cy + 4, f"{s['oe']:.2f}", 12, g.INK, tabular=True)
height = g.footnote(svg, ["ZL3b, IT2a, GC2a, FG2a, CD2a · T442b map for native alphabets", "t742_pairs.py · seeds 742"], g.host_specs(),
                    ["ZL3b, IT2a and GC2a are references recomputed under page exchange; O/E is larger than T658's paragraph-exchange 1.37."],
                    366, "https://github.com/nmoinvaz/voynich-log")
(out / "t742.svg").write_text(svg.finish(height))
