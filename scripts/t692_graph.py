"""T692: items 6 and 10 per hand against their thresholds, ZL3b; gate passes marked.
Usage: python3 -B t692_graph.py RESULTS_DIR   (reads score_*_ZL3b.json and gate.json; writes t692.svg)"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g  # noqa: E402

R = Path(sys.argv[1]); GR = ["1", "2", "3", "5", "A-1"]
s6 = json.loads((R / "score_6_ZL3b.json").read_text()); s10 = json.loads((R / "score_10_ZL3b.json").read_text()); gate = json.loads((R / "gate.json").read_text())
W, X0, PW, PH = 700, 90, 260, 200
svg = g.Svg(W)
svg.text(16, 24, "Items 6 and 10 in each hand", size=14, fill=g.INK, weight="bold")
svg.text(16, 42, "ZL3b. Bars: hand value; line: the item's own threshold. No hand passes the gate (item 6) and item 10 has no plant.", size=10)
panels = [("Item 6: echo peak", [s6[h]["peak"] for h in GR], [s6[h]["boot_lo"] for h in GR], [s6[h]["boot_hi"] for h in GR], .05, (-.2, .3), s6["all"]["peak"]),
          ("Item 10: end lock", [s10[h]["value"] for h in GR], [s10[h]["layouts"] and min(y["boot_lo"] for y in s10[h]["layouts"].values()) for h in GR],
           [s10[h]["layouts"] and min(y["boot_hi"] for y in s10[h]["layouts"].values()) for h in GR], .777, (.6, .9), s10["all"]["value"])]
for pi, (title, vals, lo, hi, thr, (a, b), pooled) in enumerate(panels):
    x0 = X0 + pi * (PW + 90); y0 = 80
    xm, ym = g.axes(svg, x0, y0, PW, PH, (0.4, 5.6), (a, b), "hand", title, xfmt=lambda v: "", yfmt=lambda v: f"{v:g}")
    for i, h in enumerate(GR, 1):
        svg.text(xm(i), y0 + PH + 16, h, size=11, fill=g.INK, anchor="middle")
        if vals[i - 1] is None: continue
        svg.line(xm(i), ym(max(a, lo[i - 1])), xm(i), ym(min(b, hi[i - 1])), g.INK_SOFT)
        passed = gate.get(f"ZL3b_{h}", {}).get("pass") if pi == 0 else None
        g.marker(svg, "diamond" if passed else "circle", xm(i), ym(vals[i - 1]), g.SERIES[0 if vals[i - 1] >= thr else 1],
                 f"hand {h}: {vals[i - 1]:.3f}, 95% over pages [{lo[i - 1]:.3f}, {hi[i - 1]:.3f}]; gate " + ("passed" if passed else "not passed" if pi == 0 else "none (no plant)"))
    svg.line(x0, ym(thr), x0 + PW, ym(thr), g.INK)
    svg.text(x0 + PW - 4, ym(thr) - 4, f"threshold {thr:g}", size=10, anchor="end")
    svg.line(x0, ym(pooled), x0 + PW, ym(pooled), g.INK_SOFT)
    svg.text(x0 + 4, ym(pooled) - 4, f"pooled {pooled:.3f}", size=10)
g.legend(svg, W - 16, 64, [("at or above threshold", g.SERIES[0]), ("below", g.SERIES[1])])
h = g.footnote(svg, ["ZL3b-n, hands from $H", "t389_panel.item6, t402_end_lock.windows; intervals: page bootstrap, descriptive", "item 6 gate: 0 of 5 hands pass at half and at full pooled effect"],
               g.host_specs(), [], 80 + PH + 60)
(R / "t692.svg").write_text(svg.finish(h)); print("wrote", R / "t692.svg")
