"""Share of eligible opening pairs with raw two-sided p below .05, per text. Usage: t665_graph.py RESULTS_DIR"""
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402

out = Path(sys.argv[1])
rows = json.loads((out / "descriptive.json").read_text())
for r in rows:
    print(f"{r['text']:12s} {r['raw05']:3d}/{r['eligible']:3d} = {100 * r['raw05'] / r['eligible']:5.1f}%  "
          f"BH excesses {r['excess']}")

W, X0, Y0, PW, RH = 920, 180, 100, 600, 26
PH = RH * len(rows)
svg = dg.Svg(W)
dg.caption(svg, 24, 24, "Prose line openings look like their shuffles; the Voynich's do not",
           "Eligible ordered pairs of opening classes whose exact two-sided p is below .05, before BH. "
           "Labels give the passing excesses after BH at .05.")
dg.legend(svg, W - 40, 72, [("scored prose manuscript", dg.SERIES[0]), ("Voynich ZL3b, T658", dg.SERIES[1])])
X, Y = dg.axes(svg, X0, Y0, PW, PH, (0, 35), (len(rows) + .5, .5), "eligible pairs with raw p < .05 (%)",
               "text", xfmt=lambda v: f"{v:.0f}", yfmt=lambda v: " " * 14)  # pushes the title left of the row names
x5 = X(5)
svg.add(f'<line x1="{x5:.1f}" y1="{Y0}" x2="{x5:.1f}" y2="{Y0 + PH}" stroke="{dg.INK_SOFT}" '
        f'stroke-width="1" stroke-dasharray="4 4"/>')
svg.text(x5 + 4, Y0 - 6, "5%: no dependence", size=10)
for i, r in enumerate(rows, 1):
    share = 100 * r["raw05"] / r["eligible"]
    color = dg.SERIES[1] if r["text"].startswith("ZL3b") else dg.SERIES[0]
    y = Y(i)
    svg.text(X0 - 8, y + 4, r["text"], size=11, fill=dg.INK, anchor="end")
    dg.marker(svg, "circle", X(share), y, color,
              f"{r['text']}: {r['raw05']} of {r['eligible']} pairs ({share:.1f}%), {r['excess']} BH excesses")
    svg.text(X(share) + 14, y + 4, f"{r['excess']} BH", size=10, tabular=True)
zl = next(i for i, r in enumerate(rows, 1) if r["text"].startswith("ZL3b"))
dg.callout(svg, X(100 * rows[zl - 1]["raw05"] / rows[zl - 1]["eligible"]), Y(zl), f"{rows[zl - 1]['raw05']} of {rows[zl - 1]['eligible']}", dx=-60, dy=18)
dg.better_hint(svg, X0, Y0, PW, PH, "axis", label="more pairs")
bottom = Y0 + PH + 60
height = dg.footnote(svg, ["scripts/t665_pairs.py with T658's t658_pairs.py", "T652 loader and blocks"],
                     dg.host_specs(), [], bottom, "https://github.com/nmoinvaz/voynich-log")
(out / "t665.svg").write_text(svg.finish(height))
