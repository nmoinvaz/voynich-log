"""T690: each cell's value of items 2 and 7 against the item's threshold, gate passes marked.
Usage: python3 -I -B t690_graph.py RESULTS_DIR   (reads score_*.json and the plan's R367 ranges; writes t690.svg)"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g  # noqa: E402

R = Path(sys.argv[1])
CELLS = ["1", "2", "3", "5", "A-1"]
LANG = {"1": "A", "2": "B", "3": "B", "5": "B", "A-1": "A"}
R367 = {"A": {"R_es": (.09, .24), "R_ee": (.08, .23), "R_ss": (.10, .34)}, "B": {"R_es": (.08, .19), "R_ee": (.07, .17), "R_ss": (.08, .27)}}
S = {r: {c: json.loads((R / f"score_{r}_{c}.json").read_text()) for c in CELLS} for r in ("ZL3b", "IT2a")}
COL = {"ZL3b": g.SERIES[0], "IT2a": g.SERIES[1]}
W, PW, PH = 920, 230, 150
svg = g.Svg(W)
svg.text(16, 24, "Items 2 and 7 in each hand: value against threshold", size=14, fill=g.INK, weight="bold")
svg.text(16, 42, "Blue ZL3b, orange IT2a. Circle: plant found in 16 of 20 (gate passed). Triangle: gate failed. Square: item 7 has no plant (descriptive).", size=10)
panels = [("Item 2: MI z of L to F (gate: MI half)", "MI z", lambda v: v["item2"]["mi_z"], "testable_mi", (0, 80), 4, "above"),
          ("Item 2: same-glyph z (gate: same-glyph half)", "same-glyph z", lambda v: v["item2"]["same_z"], "testable_same", (-9, 1), -4, "below"),
          ("Item 7: R end-start", "R", lambda v: v["item7"]["R_es"], None, (-.02, .3), "R_es", "band"),
          ("Item 7: R end-end", "R", lambda v: v["item7"]["R_ee"], None, (-.04, .3), "R_ee", "band"),
          ("Item 7: R start-start", "R", lambda v: v["item7"]["R_ss"], None, (-.04, .4), "R_ss", "band")]
pos = [(70, 80), (390, 80), (70, 320), (390, 320), (710, 320)]
for (title, yl, f, gk, yr, thr, kind), (X0, Y0) in zip(panels, pos):
    svg.text(X0 - 40, Y0 - 12, title, size=11, fill=g.INK, weight="bold")
    xm, ym = g.axes(svg, X0, Y0, PW, PH, (0.4, 5.6), yr, "hand or cell", yl, xfmt=lambda v: "", yfmt=lambda v: f"{v:g}")
    for i, c in enumerate(CELLS, 1):
        svg.text(xm(i), Y0 + PH + 14, c, size=11, fill=g.INK, anchor="middle")
        if kind == "band":
            lo, hi = R367[LANG[c]][thr]
            svg.add(f'<rect x="{xm(i) - 16:.1f}" y="{ym(hi * 1.5):.1f}" width="32" height="{ym(lo / 1.5) - ym(hi * 1.5):.1f}" fill="{g.GRID}" opacity=".8"/>')
    if kind != "band":
        svg.line(X0, ym(thr), X0 + PW, ym(thr), g.INK)
        svg.text(X0 + PW - 2, ym(thr) - 4, f"threshold {thr:g}", size=10, anchor="end", fill=g.INK)
    for r, dx in (("ZL3b", -7), ("IT2a", 7)):
        for i, c in enumerate(CELLS, 1):
            v = f(S[r][c]); ok = S[r][c][gk] if gk else None
            shape = "square" if gk is None else "circle" if ok else "triangle-down"
            g.marker(svg, shape, xm(i) + dx, ym(max(yr[0], min(yr[1], v))), COL[r], f"{r} cell {c}: {v:.3f}" + ("" if gk is None else f", gate {'passed' if ok else 'failed'}"))
svg.text(16, 236, "Grey bars in the item 7 panels: the call's 'in' band, T367's natural range widened 1.5 each way, for the cell's language (A for 1 and A-1, B for 2, 3, 5).", size=10)
h = g.footnote(svg, ["ZL3b-n and IT2a-n, hands from $H", "scripts/t690_hands.py", "item 2 primary gate (MI and same-glyph together) failed in every cell"], g.host_specs(), [], 320 + PH + 40)
(R / "t690.svg").write_text(svg.finish(h)); print("wrote", R / "t690.svg")
