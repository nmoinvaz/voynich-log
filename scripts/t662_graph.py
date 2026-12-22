"""T662: planted detection per class against the planted excess.
Usage: python3 -B t662_graph.py RESULTS_DIR   (reads gate_*.json; writes t662.svg)"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g  # noqa: E402

R = Path(sys.argv[1])
gates = {n: json.loads((R / f"gate_{n}.json").read_text()) for n in ("ZL3b", "IT2a", "GC2a")}
W, H, X0, Y0, PW, PH = 640, 420, 70, 80, 500, 240
svg = g.Svg(W)
svg.text(16, 24, "Power to see a planted tie across a page turn", size=14, fill=g.INK, weight="bold")
svg.text(16, 42, "Detections of 20 planted shuffles at p < .01, by hits added. Circle: facing. Square: turned. 16 of 20 passes the gate.", size=10)
xm, ym = g.axes(svg, X0, Y0, PW, PH, (2, 8), (0, 20), "hits of the seven pairs planted per class", "detected of 20",
                xfmt=lambda v: f"{v:g}", yfmt=lambda v: f"{v:g}")
svg.line(X0, ym(16), X0 + PW, ym(16), g.INK_SOFT)
svg.text(X0 + PW - 4, ym(16) - 4, "gate: 16", size=10, anchor="end")
colors = dict(zip(gates, g.SERIES))
g.legend(svg, W - 16, 64, [(n, colors[n]) for n in gates])
for n, gt in gates.items():
    for kind, shape in (("facing", "circle"), ("turned", "square")):
        c = gt["classes"][kind]
        pts = [(int(k), v) for k, v in c["sweep"].items() if int(k) <= 8]
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            svg.line(xm(x1), ym(y1), xm(x2), ym(y2), colors[n], 1)
        for x, y in pts:
            g.marker(svg, shape, xm(x), ym(y), colors[n], f"{n} {kind}: {x} planted, {y} of 20 detected")
        t = c["target"]
zl = gates["ZL3b"]["classes"]["turned"]
g.callout(svg, xm(zl["target"]), ym(zl["detected"]), "planted strength: 4 to 5 hits", dx=-10, dy=-70)
g.better_hint(svg, X0, Y0, PW, PH, "corner", label="more power")
h = g.footnote(svg, ["ZL3b-n, IT2a-n, GC2a via T442 table", "scripts/t662_turn.py, Random(662), 10,000 draws"], g.host_specs(),
               ["gate failed in every reading, no observed count; plants past 5 hits stall (few tops open o, d, q)"], Y0 + PH + 60)
(R / "t662.svg").write_text(svg.finish(h)); print("wrote", R / "t662.svg")
