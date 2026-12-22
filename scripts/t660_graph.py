"""T660: O/E of a gallows-opening line below a gallows-opening line inside paragraphs, per reading and section.
Usage: python3 -B t660_graph.py RESULTS_DIR   (reads repro.json and gc.json; writes t660.svg)"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g  # noqa: E402

R = Path(sys.argv[1])
rep, gc = json.loads((R / "repro.json").read_text()), json.loads((R / "gc.json").read_text())
readings = [("ZL3b", rep["ZL3b|direct"]), ("IT2a", rep["IT2a|direct"]), ("GC2a", gc)]
W, H, X0, Y0, PW, PH = 640, 400, 70, 80, 500, 230
svg = g.Svg(W)
svg.text(16, 24, "Gallows lines below gallows lines inside paragraphs", size=14, fill=g.INK, weight="bold")
svg.text(16, 42, "O/E under T636's shuffle that keeps each line's paragraph role. Labels give the lower-tail p from 2,000 shuffles.", size=10)
xm, ym = g.axes(svg, X0, Y0, PW, PH, (0.4, 3.6), (0, 1.4), "reading", "O/E of gallows-below-gallows line pairs",
                xfmt=lambda v: dict(zip((1, 2, 3), (n for n, _ in readings))).get(v, ""), yfmt=lambda v: f"{v:g}")
svg.line(X0, ym(1), X0 + PW, ym(1), g.INK_SOFT)
colors = {"A": g.SERIES[0], "B": g.SERIES[1]}
g.legend(svg, W - 16, 64, [("Currier A", colors["A"]), ("Currier B", colors["B"])])
for i, (name, r) in enumerate(readings, 1):
    for lg, dx in (("A", -28), ("B", 28)):
        c = r["cells"][f"{lg}|type|within"]
        ratio = c["o"] / c["e"]
        x, y = xm(i) + dx, ym(ratio)
        g.marker(svg, "circle" if lg == "A" else "square", x, y, colors[lg],
                 f"{name} {lg}: O {c['o']}, E {c['e']:.3f}, O/E {ratio:.3f}, p {c['p']:.5f}")
        svg.text(x, y - 12, f"{ratio:.2f} (p {c['p']:.3f})", size=10, fill=g.INK, anchor="middle")
g.callout(svg, xm(3) - 28, ym(gc["cells"]["A|type|within"]["o"] / gc["cells"]["A|type|within"]["e"]), "GC2a A: shortage returns", dx=-120, dy=70)
g.better_hint(svg, X0, Y0, PW, PH, "right", label="fewer pairs", reverse=True)
h = g.footnote(svg, ["ZL3b-n, IT2a-n, GC2a-n via T442 table", "scripts/t660_gallows.py, Random(636)"], g.host_specs(),
               ["A across breaks failed calibration in all three readings and is withheld"], Y0 + PH + 60)
(R / "t660.svg").write_text(svg.finish(h)); print("wrote", R / "t660.svg")
