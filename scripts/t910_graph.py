"""T910: how far above the rotation null the paragraphs' word repeats stand, by cell."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t910"
cells = json.loads((out / "score.json").read_text())["cells"]
names = ["ZL3b:A", "IT2a:A", "ZL3b:B", "IT2a:B"]

svg = g.Svg(760)
svg.text(18, 26, "Paragraphs repeat words more than a shifted cut, in B by 3.8% (ZL) and 4.6% (IT2a)", 17, g.INK, weight="bold")
svg.text(18, 48, "Excess of C over the null mean, where each page's words are rotated and re-cut at the real paragraph sizes.")
svg.text(18, 66, "The bar runs from the excess to its 95% upper bound. A cells failed the gate on detection.")
left, top, width, height = 80, 110, 620, 300
xmap, ymap = g.axes(svg, left, top, width, height, (.5, 4.5), (0, 10), "cell (Currier language, reading)",
                    "excess of C over the rotation null (%)", xfmt=lambda v: dict(zip((1, 2, 3, 4), names)).get(v, ""),
                    yfmt=lambda v: f"{v:.0f}")
for i, n in enumerate(names, 1):
    c = cells[n]; s = c["score"]; x = xmap(i)
    svg.line(x, ymap(100 * s["excess"]), x, ymap(100 * s["upper"]), g.SERIES[0], 3)
    g.marker(svg, "circle", x, ymap(100 * s["excess"]), g.SERIES[0], f"{n} real: {100 * s['excess']:.2f}%, p = {s['p']:.3f}")
    g.marker(svg, "diamond", x + 18, ymap(100 * c["gate"]["plant_excess"]), g.SERIES[1], f"{n} plant: {100 * c['gate']['plant_excess']:.2f}%")
g.callout(svg, xmap(4), ymap(100 * cells["IT2a:B"]["score"]["excess"]), "IT2a B, p = .004", -90, -40)
g.callout(svg, xmap(3), ymap(100 * cells["ZL3b:B"]["score"]["excess"]), "ZL B, p = .016", -90, -40)
g.legend(svg, left + width, 92, [("real, with 95% upper bound", g.SERIES[0]), ("homing plant at the .4 share", g.SERIES[1])])
bottom = g.footnote(svg, ["ZL3b-n, IT2a-n, pages with two paragraphs of 10 words", "t910_par.py · Random(f'910:{label}')"],
                    g.host_specs(), ["ZL B and IT2a B are the only cells that passed the gate."], top + height + 40,
                    "https://github.com/nmoinvaz/voynich-log")
(out / "t910.svg").write_text(svg.finish(bottom))
print("| Cell | excess | upper | plant | p | call |\n|---|---:|---:|---:|---:|---|")
for n in names:
    c = cells[n]; s = c["score"]
    print(f"| {n} | {100 * s['excess']:.2f}% | {100 * s['upper']:.2f}% | {100 * c['gate']['plant_excess']:.2f}% | {s['p']:.3f} | {c['call']} |")
