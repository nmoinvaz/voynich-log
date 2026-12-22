"""T739: detection of a planted 1.37 ratio against E, per plant design.
Usage: python3 -B t739_graph.py RESULTS_DIR   (reads sweep_0..3.json; writes t739.svg)"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g  # noqa: E402

R = Path(sys.argv[1])
pts = sorted((p for i in range(4) for p in json.loads((R / f"sweep_{i}.json").read_text())), key=lambda p: p["E"])
rec = json.loads((R / "recommendation.json").read_text())
names = [("fixed", "fixed total, 95th-percentile cut"), ("binomial", "binomial plant"), ("midp", "fixed total, mid-p cut")]
W, X0, Y0, PW, PH = 700, 70, 90, 500, 260
svg = g.Svg(W)
svg.text(16, 24, "Detection of a planted 1.37 ratio against E, by plant design", size=14, fill=g.INK, weight="bold")
svg.text(16, 42, "ZL3b line openers in 16 random page subsets, 200 planted trials per point. Dashed line: 80%.", size=10)
xm, ym = g.axes(svg, X0, Y0, PW, PH, (2, 160, "log"), (0, 100), "expected seven-pair count E (log scale)", "detected of 200 trials (%)",
                xfmt=lambda v: f"{v:g}", yfmt=lambda v: f"{v:g}")
svg.line(X0, ym(80), X0 + PW, ym(80), g.INK_SOFT)
colors = dict(zip((n for n, _ in names), g.SERIES))
shapes = dict(zip((n for n, _ in names), g.SHAPES))
g.legend(svg, W - 16, 64, [(label, colors[n]) for n, label in names])
for n, label in names:
    d = [(p["E"], 100 * p["detect"][n] / 200) for p in pts]
    for (x1, y1), (x2, y2) in zip(d, d[1:]):
        svg.line(xm(x1), ym(y1), xm(x2), ym(y2), colors[n], 1.5)
    for p, (x, y) in zip(pts, d):
        g.marker(svg, shapes[n], xm(x), ym(y), colors[n], f"{label}, E {x:.1f}: {p['detect'][n]} of 200, false positives {p['size'][n]:.3f}")
b = rec["criteria"]["binomial"]["e80"]
g.callout(svg, xm(b), ym(80), f"binomial reaches 80% at E {b:.0f}", dx=-20, dy=-70)
f = rec["criteria"]["fixed"]["e80"]
g.callout(svg, xm(f), ym(100), f"fixed: jump from 1% to 100% at E 15 to 20", dx=-170, dy=40)
g.better_hint(svg, X0, Y0, PW, PH, "right", label="more power")
fp = ", ".join(f"{n} {rec['criteria'][n]['max_fp']:.3f}" for n, _ in names)
h = g.footnote(svg, ["ZL3b-n openers, T721 and T705 code", "scripts/t739_gate.py, Random(739), 10,000 exchanges per subset", f"largest false-positive rate: {fp}"],
               g.host_specs(), [], Y0 + PH + 60)
(R / "t739.svg").write_text(svg.finish(h)); print("wrote", R / "t739.svg")
print("E", [f"{p['E']:.1f}" for p in pts])
for n, _ in names:
    print(n, [f"{100 * p['detect'][n] / 200:.0f}" for p in pts])
