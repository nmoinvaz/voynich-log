"""Draw the T492 controls: extra glyph-mix change across paragraph starts by signs swapped.
Usage: t492_graph.py RESULTS_DIR"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import data_graphs as dg  # noqa: E402

out = Path(sys.argv[1]); res = json.load(open(out / "t492.json"))
NAMES = {0: "no swap", 2: "1 exchange (2 signs)", 3: "3 signs rotate (rule)", 4: "2 exchanges (4 signs)",
         6: "3 exchanges (6 signs)"}
rows = [(f"Latin {L}, {n}", res[f"{L} control {k}"], dg.SERIES[0 if L == "A" else 1])
        for L in "AB" for k, n in NAMES.items()]
W, x, y, pw, rh = 760, 220, 62, 420, 24
h = rh * len(rows)
svg = dg.Svg(W)
dg.caption(svg, 16, 22, "Control failed in A: 3 swapped signs give p .0137, above the .01 bar",
           "Extra glyph-count change across paragraph starts, seed 492. Voynich not scored.")
xm, ym = dg.axes(svg, x, y, pw, h, (-.02, .1), (0, len(rows)), "JSD across minus within (bits)", "signs changed at each paragraph start",
                 yfmt=lambda v: " " * 40)
svg.line(xm(0), y, xm(0), y + h, dg.INK_SOFT)
for i, (name, r, col) in enumerate(rows):
    py = y + i * rh + 6; v = r["diff"]; x0, x1 = sorted((xm(0), xm(v)))
    svg.add(f'<rect x="{x0:.1f}" y="{py}" width="{max(x1 - x0, 1):.1f}" height="{rh - 11}" fill="{col}">'
            f'<title>{name}: {v:+.4f} bits, p {r["p"]:.4f}</title></rect>')
    svg.text(x - 8, py + rh - 15, name, size=11, fill=dg.INK, anchor="end")
    svg.text(x1 + 6, py + rh - 15, f"{v:+.3f}  (p {r['p']:.4f})", size=10, tabular=True)
dg.better_hint(svg, x, y, pw, h, "axis", label="more shift")
height = dg.footnote(svg, ["scripts/t492_swaps.py", "Latin Bible"], dg.host_specs(), [], y + h + 36,
                     "github.com/nmoinvaz/voynich-log")
(out / "t492.svg").write_text(svg.finish(height))
for name, r, _ in rows: print(f"{name:40} {r['diff']:+.4f} p {r['p']:.4f}")
