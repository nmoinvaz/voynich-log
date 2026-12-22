"""T720: each cell's item 10 value against its scaled bar, ZL3b; gate passes marked. Item 6 was not gated.
Usage: python3 -B t720_graph.py RESULTS_DIR   (reads gate.json, real_10_ZL3b.json; writes t720.svg)"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g  # noqa: E402

R = Path(sys.argv[1]); CELLS = ["1A", "2B", "3A", "3B", "5B", "A-1A"]; GRP = {"1A": ("1", "A"), "2B": ("2", "B"), "3A": ("3", "A"), "3B": ("3", "B"), "5B": ("5", "B"), "A-1A": ("A-1", "A")}
gate = json.loads((R / "gate.json").read_text()); s10 = json.loads((R / "real_10_ZL3b.json").read_text())
W, X0, PW, PH, Y0 = 640, 90, 480, 220, 80
svg = g.Svg(W)
svg.text(16, 24, "Item 10 (end lock) by hand and layout, against bars scaled to the plant", size=14, fill=g.INK, weight="bold")
svg.text(16, 42, "ZL3b. Dash: 95th percentile of 20 within-word-shuffled bases. Diamond: half plant present in 16+ of 20 (gate passed). Item 6 was not gated.", size=10)
xm, ym = g.axes(svg, X0, Y0, PW, PH, (0.4, 6.6), (0.2, 0.9), "cell (hand, layout)", "end lock", xfmt=lambda v: "", yfmt=lambda v: f"{v:g}")
for i, c in enumerate(CELLS, 1):
    gp, lg = GRP[c]; v = s10[gp]["layouts"][lg]["value"]; bar = gate[f"10_ZL3b_{c}"]["bar"]; ok = gate[f"10_ZL3b_{c}"]["pass"]; hv = c in ("1A", "2B", "3B")
    svg.text(xm(i), Y0 + PH + 16, c + ("" if hv else "*"), size=11, fill=g.INK, anchor="middle")
    svg.line(xm(i) - 18, ym(bar), xm(i) + 18, ym(bar), g.INK)
    g.marker(svg, "diamond" if ok else "circle", xm(i), ym(v), g.SERIES[0 if v > bar else 1], f"cell {c}: value {v:.3f}, scaled bar {bar:.3f}, half plant present {gate[f'10_ZL3b_{c}']['half']} of 20; " + ("gate passed" if ok else "gate not passed"))
svg.line(X0, ym(.777), X0 + PW, ym(.777), g.INK_SOFT); svg.text(X0 + PW - 4, ym(.777) - 4, "T692's pooled bar .777", size=10, anchor="end")
g.legend(svg, W - 16, 64, [("value above its bar", g.SERIES[0]), ("below", g.SERIES[1])])
h = g.footnote(svg, ["ZL3b-n, hands from $H; * descriptive cell (not in the verdict)", "t402_end_lock.windows, unchanged; plant q = .70 from the pooled calibration", "Bibles also clear their own bars (.21-.28): the scaled bar tests presence, not the .777 level"], g.host_specs(), [], Y0 + PH + 60)
(R / "t720.svg").write_text(svg.finish(h)); print("wrote", R / "t720.svg")
