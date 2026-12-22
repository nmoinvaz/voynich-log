"""Draw T614: edge excess per 500-word block against block index, one series per hand.
Usage: t614_graph.py RESULTS_DIR   (needs t614.json from a scored run)"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import data_graphs as dg  # noqa: E402

out = Path(sys.argv[1]); res = json.load(open(out / "t614.json"))
names = {"1": "hand 1", "2": "hand 2", "3": "hand 3"}
W, x, y, w, h = 720, 70, 70, 600, 300
nmax = max(len(res[k]["edge"]) for k in "123")
svg = dg.Svg(W)
dg.caption(svg, 16, 22, "Edge excess per 500-word block, pages in binding order",
           "Last glyph to next first glyph, in bits above the shuffled baseline")
xm, ym = dg.axes(svg, x, y, w, h, (1, nmax), (0, .45), "block index (500 words, binding order)", "edge excess (bits)")
for lvl, label in ((.25, "B level +.25"), (.138, "A level +.138")):
    py = ym(lvl)
    svg.add(f'<line x1="{x}" y1="{py:.1f}" x2="{x + w}" y2="{py:.1f}" stroke="{dg.INK_SOFT}" stroke-width="1" stroke-dasharray="4 3"/>')
    svg.text(x + w - 4, py - 4, label, size=10, anchor="end")
items = []
for i, k in enumerate("123"):
    col = dg.SERIES[i]; e = res[k]["edge"]
    pts = " ".join(f"{xm(j + 1):.1f},{ym(v):.1f}" for j, v in enumerate(e))
    svg.add(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="1.5"/>')
    for j, v in enumerate(e):
        dg.marker(svg, dg.SHAPES[i], xm(j + 1), ym(v), col, f"{names[k]}, block {j + 1}: {v:+.3f}")
    items.append((f"{names[k]}: rho {res[k]['rho']:+.2f}, p {res[k]['p']:.3f}", col))
dg.legend(svg, x + w, y - 14, items)
height = dg.footnote(svg, ["scripts/t614_practice_perm.py", "ZL3b"], dg.host_specs(), [], y + h + 50, "github.com/nmoinvaz/voynich-log")
(out / "t614.svg").write_text(svg.finish(height))
print(out / "t614.svg")
