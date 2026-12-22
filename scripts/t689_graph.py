"""T689: each item's per-hand value against its bar, ZL3b and IT2a, size-matched gate passes marked.
Usage: python3 -B t689_graph.py RESULTS_DIR   (reads score_*.json and resample_*_*.json; writes t689.svg)"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g  # noqa: E402

R = Path(sys.argv[1])
CELLS = ["1/A", "2/B", "3/B", "5/B", "3/A"]
LABEL = {"1/A": "hand 1 (A)", "2/B": "hand 2 (B)", "3/B": "hand 3 (B)", "5/B": "hand 5 (B)", "3/A": "hand 3 (A)"}
READ = [("ZL3b", "circle", g.SERIES[0]), ("IT2a", "diamond", g.SERIES[1])]
score = {r: json.loads((R / f"score_{r}.json").read_text()) for r, _, _ in READ}
gate = {}
for r, _, _ in READ:
    gate[r] = {}
    for f in sorted(R.glob(f"resample_{r}_*.json")):
        gate[r].update(json.loads(f.read_text()))
PANELS = [("1", "Item 1, word parts: both-off minus first-off pair-MI ratio (T219)", .30, "gain", (-.2, 1.2), "ratio difference"),
          ("3", "Item 3, first glyph first: z of end to first glyph given the rest", 3.0, "f_given_rest", (0, 14), "z")]
W, X0, PW, PH = 700, 80, 560, 150
svg = g.Svg(W)
svg.text(16, 24, "Items 1 and 3 in each hand", size=14, fill=g.INK, weight="bold")
svg.text(16, 42, "Filled marks: value of the hand's own pages. ✓ = size-matched pooled draws positive in 16 of 20 (exploratory gate; the rule has no plant).", size=10)
svg.text(16, 56, "Hands 5 and 3 (A) have under 4,000 adjacent pairs: shown, not scored. Bar = the item's own threshold.", size=10)
g.legend(svg, W - 16, 76, [(r, c) for r, _, c in READ])
y = 96
for item, title, bar, key, yr, ylab in PANELS:
    svg.text(16, y - 6, title, size=12, fill=g.INK, weight="bold")
    xm, ym = g.axes(svg, X0, y, PW, PH, (0.4, len(CELLS) + .6), yr, "hand (Currier language of the cut)", ylab,
                    xfmt=lambda v: "", yfmt=lambda v: f"{v:g}")
    for i, c in enumerate(CELLS, 1):
        svg.text(xm(i), y + PH + 15, LABEL[c], size=11, fill=g.INK, anchor="middle")
    svg.line(X0, ym(bar), X0 + PW, ym(bar), g.INK)
    svg.text(X0 + PW + 4, ym(bar) + 4, f"bar {bar:g}", size=10, fill=g.INK)
    for (r, shape, col), dx in zip(READ, (-10, 10)):
        for i, c in enumerate(CELLS, 1):
            v = score[r][c]["items"][item][key]
            tag = " (below floor, not scored)" if not score[r][c]["scored"] else ""
            g.marker(svg, shape, xm(i) + dx, ym(v), col, f"{r} {LABEL[c]}: {v:.2f}{tag}")
            if gate[r].get(c, {}).get("gate", {}).get(item):
                svg.text(xm(i) + dx, ym(v) - 10, "✓", size=11, fill=g.INK, anchor="middle", weight="bold")
    y += PH + 70
foot = ["ZL3b-n and IT2a-n, hands from $H", "scripts/t689_hands.py through t389_panel.item1 and item3, unchanged",
        "bars: item 1 gain .30 and best cell a>=1, b>=1; item 3 z >= 3 and above the reverse"]
h = g.footnote(svg, foot, g.host_specs(), [], y)
(R / "t689.svg").write_text(svg.finish(h))
print("wrote", R / "t689.svg")
for item, _, bar, key, *_ in PANELS:
    for r, _, _ in READ:
        print(item, r, {c: round(score[r][c]["items"][item][key], 2) for c in CELLS})
