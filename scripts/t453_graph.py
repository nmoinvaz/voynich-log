"""Draw the T453 comparison: extra JSD at marked line starts, turning-disk control against the Voynich.
Usage: t453_graph.py RESULTS_DIR"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import data_graphs as dg  # noqa: E402

out = Path(sys.argv[1]); res = json.load(open(out / "t453.json"))
rows = [(f"Latin {L}, {s:.0%} of signs turn", res[f"{L} control {s} seed 0"], dg.SERIES[0]) for L in "AB" for s in (1, .5, .25)]
rows += [(f"Voynich {L}", res[L], dg.SERIES[1]) for L in "AB"]
W, x, y, w, rh = 720, 190, 56, 440, 26
h = rh * len(rows)
svg = dg.Svg(W)
dg.caption(svg, 16, 22, "No disk turn at rare line openers", "Extra glyph-count change at marked line starts over ordinary ones")
xm, ym = dg.axes(svg, x, y, w, h, (0, .35), (0, len(rows)), "JSD difference (bits)", "line starts marked", yfmt=lambda v: " " * 50)
for i, (name, r, col) in enumerate(rows):
    py = y + i * rh + 6; v = r["diff"]
    svg.add(f'<path d="{dg.bar_path(x, py, max(xm(v) - x, 1), rh - 12)}" fill="{col}"><title>{name}: {v:+.4f} bits, p {r["p"]:.4f}</title></path>')
    svg.text(x - 8, py + rh - 16, name, size=11, fill=dg.INK, anchor="end")
    svg.text(xm(max(v, 0)) + 6, py + rh - 16, f"{v:+.3f}  (p {r['p']:.4f})", size=10, tabular=True)
dg.better_hint(svg, x, y, w, h, "axis", label="more shift")
bottom = y + h + 36
height = dg.footnote(svg, ["scripts/t453_disk.py", "ZL3b"], dg.host_specs(), [], bottom, "github.com/nmoinvaz/voynich-log")
(out / "t453.svg").write_text(svg.finish(height))
for name, r, _ in rows: print(f"{name:32} {r['diff']:+.4f} p {r['p']:.4f}")
