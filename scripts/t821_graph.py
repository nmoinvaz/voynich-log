"""T821: detection of a planted 1.37 ratio by design, at each size, on ZL3b and IT2a openers."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t821"


def sweep(arm):
    rows = [r for s in range(4) for r in json.loads((out / f"t739/{arm}/sweep_{s}.json").read_text())]
    return sorted(rows, key=lambda r: r["E"])


series = [
    ("binomial plant, ZL3b", g.SERIES[0], "circle", sweep("zl"), "binomial", ""),
    ("binomial plant, IT2a", g.SERIES[1], "square", sweep("it2a"), "binomial", ""),
    ("fixed plant, ZL3b", g.SERIES[2], "triangle", sweep("zl"), "fixed", "5 4"),
    ("fixed plant, IT2a", g.SERIES[-1], "diamond", sweep("it2a"), "fixed", "5 4"),
]
svg = g.Svg(760)
svg.text(18, 26, "A binomial plant is detected smoothly on IT2a as on ZL3b", 17, g.INK, weight="bold")
svg.text(18, 48, "Share of 200 planted copies of the seven-pair count whose total passes the p < .05 cut, "
                 "by the expected count E of the opener subset.")
svg.text(18, 66, "The fixed plant jumps from a few percent to every copy within a few counts of E.")
left, top, width, height = 80, 130, 620, 290
xmap, ymap = g.axes(svg, left, top, width, height, (3, 140, "log"), (0, 105), "expected count E of the subset (log scale)",
                    "copies detected (%, higher is better)", xfmt=lambda v: f"{v:g}", yfmt=lambda v: f"{v:.0f}")
pts = {i: [(xmap(r["E"]), ymap(r["detect"][k] / 2)) for r in rows] for i, (_, _, _, rows, k, _) in enumerate(series)}
for i, (name, color, shape, rows, k, dash) in enumerate(series):
    path = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts[i])
    d = f' stroke-dasharray="{dash}"' if dash else ""
    svg.add(f'<polyline points="{path}" fill="none" stroke="{color}" stroke-width="2"{d}/>')
    for r, (x, y) in zip(rows, pts[i]):
        g.marker(svg, shape, x, y, color, f"{name}, E {r['E']:.1f}: {r['detect'][k] / 2:.0f}%")
svg.line(left, ymap(80), left + width, ymap(80), g.INK_SOFT)
svg.text(left + width - 4, ymap(80) - 6, "80%", 12, g.INK_SOFT, anchor="end")
x, y = pts[1][-6]
g.callout(svg, x, y, "IT2a binomial at 80% from E 40.1", -20, 130)
g.better_hint(svg, left, top, width, height, "right", label="detected")
g.legend(svg, left + width, 92, [(n, c) for n, c, *_ in series[:2]])
g.legend(svg, left + width, 112, [(n + " (dashed)", c) for n, c, *_ in series[2:]])
bottom = g.footnote(svg, ["ZL3b-n, IT2a-n openers", "t739_gate.py sweep"],
                    g.host_specs(), [], top + height + 40, "https://github.com/nmoinvaz/voynich-log")
(out / "t821_f829.svg").write_text(svg.finish(bottom))
print("| E (ZL3b) | binomial | fixed | E (IT2a) | binomial | fixed |\n|---:|---:|---:|---:|---:|---:|")
for a, b in zip(series[0][3], series[1][3]):
    print(f"| {a['E']:.1f} | {a['detect']['binomial'] / 2:.0f}% | {a['detect']['fixed'] / 2:.0f}% | {b['E']:.1f} | {b['detect']['binomial'] / 2:.0f}% | {b['detect']['fixed'] / 2:.0f}% |")
