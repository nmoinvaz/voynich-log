"""Passing excess pairs per scored manuscript against its line count. Usage: t665_graph.py RESULTS_DIR"""
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402

out = Path(sys.argv[1])
plan = (out / "plan.md").read_text()
passing = next(r for r in plan.splitlines() if r.startswith("Passing manuscripts:"))
passing = [k for k in passing.split(":")[1].strip(" .").split(", ") if k != "none"]
points = []
for key in passing:
    g = json.loads((out / "gate" / f"{key}.json").read_text())
    o = json.loads((out / "observed" / f"{key}.json").read_text())
    points.append((key, g["language"], g["lines"], len(o["excess"])))
    print(f"{key:4s} {g['language']:13s} {g['lines']:6d} lines  {len(o['excess']):3d} excess pairs")
print("ZL3b 4023 lines, 10 excess pairs alone, 7 replicated with GC2a")

top = max([12] + [n for *_, n in points]) + 2
W, X0, Y0, PW, PH = 900, 80, 110, 640, 300
svg = dg.Svg(W)
dg.caption(svg, 60, 24, "Directed opening pairs: scored prose manuscripts against the Voynich",
           "Passing excesses after BH at .05 within each text, T658's exact test. Dashed lines are the fixed rule's thresholds.")
dg.legend(svg, W - 40, 76, [("prose manuscript", dg.SERIES[0]), ("Voynich ZL3b", dg.SERIES[1])])
X, Y = dg.axes(svg, X0, Y0, PW, PH, (800, 16000, "log"), (0, top), "lines in the scored text blocks (log scale)",
               "passing excess pairs", xfmt=lambda v: f"{v:,.0f}", yfmt=lambda v: f"{v:.0f}")
for ref, label in ((7, "7: ordinary-like count"), (3, "3: unusual if all fall below")):
    svg.add(f'<line x1="{X0}" y1="{Y(ref):.1f}" x2="{X0 + PW}" y2="{Y(ref):.1f}" stroke="{dg.INK_SOFT}" '
            f'stroke-width="1" stroke-dasharray="4 4"/>')
    svg.text(X0 + PW + 8, Y(ref) + 4, label, size=10)
dodged = dg.dodge_markers({0: {key: (X(lines), Y(n)) for key, _, lines, n in points}})[0]
for key, lang, lines, n in points:
    x, y = dodged[key]
    dg.marker(svg, "circle", x, y, dg.SERIES[0], f"{key} ({lang}): {n} excess pairs in {lines:,} lines")
    svg.text(x + 9, y + 4, key, size=10, fill=dg.INK)
zx, zy = X(4023), Y(10)
dg.marker(svg, "circle", zx, zy, dg.SERIES[1], "ZL3b alone: 10 excess pairs in 4,023 lines")
dg.marker(svg, "circle", zx, Y(7), dg.SERIES[1], "ZL3b and GC2a: 7 replicated excess pairs")
dg.callout(svg, zx, zy, "Voynich ZL3b alone", dx=-30, dy=-26)
if points:
    best = max(points, key=lambda p: p[3])
    dg.callout(svg, X(best[2]), Y(best[3]), f"{best[0]}: {best[3]}", dx=-30, dy=-24)
dg.better_hint(svg, X0, Y0, PW, PH, "inside", label="more pairs")
bottom = Y0 + PH + 60
height = dg.footnote(svg, ["scripts/t665_pairs.py with T658's t658_pairs.py", "T652 loader"], dg.host_specs(), [],
                     bottom, "https://github.com/nmoinvaz/voynich-log")
(out / "t665.svg").write_text(svg.finish(height))
