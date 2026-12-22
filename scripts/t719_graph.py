"""T719: each hand's value of item 2's two halves against its scaled bar, gate passes marked.
Usage: python3 -I -B t719_graph.py RESULTS_DIR   (reads score_*.json; writes t719.svg)"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g  # noqa: E402

R = Path(sys.argv[1])
CELLS = ["1", "2", "3", "5", "A-1"]
S = {r: {c: json.loads((R / f"score_{r}_{c}.json").read_text()) for c in CELLS} for r in ("ZL3b", "IT2a")}
COL = {"ZL3b": g.SERIES[0], "IT2a": g.SERIES[1]}
W, PW, PH = 920, 360, 200
svg = g.Svg(W)
svg.text(16, 24, "Item 2's two halves in each hand: value against the bar scaled to the plant", size=14, fill=g.INK, weight="bold")
svg.text(16, 42, "Blue ZL3b, orange IT2a. Circle: half plant found in 16 of 20 (gate passed). Triangle: gate failed. Short bar: the hand's own bar (95th / 5th percentile of 20 unplanted bases).", size=10)
svg.text(16, 56, "Hands 1, 2, 3 decide; 5 and A-1 are descriptive. Same-glyph z is negative: below the bar means avoidance present.", size=10)
panels = [("MI half (plant 1): MI z of L to F", "MI z", "mi_z", "bar_mi", "testable_mi", (-5, 45)),
          ("Same-glyph half (plant 2): same-glyph z", "same-glyph z", "same_z", "bar_same", "testable_same", (-9, 3))]
pos = [(70, 100), (520, 100)]
for (title, yl, vk, bk, gk, yr), (X0, Y0) in zip(panels, pos):
    svg.text(X0 - 40, Y0 - 14, title, size=11, fill=g.INK, weight="bold")
    xm, ym = g.axes(svg, X0, Y0, PW // 2 + 40, PH, (0.4, 5.6), yr, "hand or cell", yl, xfmt=lambda v: "", yfmt=lambda v: f"{v:g}")
    for i, c in enumerate(CELLS, 1):
        svg.text(xm(i), Y0 + PH + 14, c, size=11, fill=g.INK, anchor="middle")
    for r, dx in (("ZL3b", -9), ("IT2a", 9)):
        for i, c in enumerate(CELLS, 1):
            s = S[r][c]
            b = max(yr[0], min(yr[1], s[bk]))
            svg.line(xm(i) + dx - 6, ym(b), xm(i) + dx + 6, ym(b), COL[r])
            v = s["value"][vk]
            ok = s[gk]
            g.marker(svg, "circle" if ok else "triangle-down", xm(i) + dx, ym(max(yr[0], min(yr[1], v))), COL[r],
                     f"{r} hand {c}: value {v:.2f}, bar {s[bk]:.2f}, gate {'passed' if ok else 'failed'}")
h = g.footnote(svg, ["ZL3b-n and IT2a-n, hands from $H", "scripts/t719_halves.py", "bars and gates from results/t719/gate_*.json"], g.host_specs(), [], 100 + PH + 50)
(R / "t719.svg").write_text(svg.finish(h)); print("wrote", R / "t719.svg")
