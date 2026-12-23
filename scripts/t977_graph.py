"""T977: excess of B's paragraph word repeats over page-mates cut at permuted paragraph sizes, by reading."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t977"
cells = json.loads((out / "score.json").read_text())["cells"]
names = ["ZL3b", "IT2a"]

svg = g.Svg(760)
svg.text(18, 26, "With the page seam kept at paragraph edges, B's paragraphs repeat words 0.9% (ZL) and 1.7% (IT2a) over the null", 17, g.INK, weight="bold")
svg.text(18, 48, "Excess of C over the mean of the page's paragraph sizes permuted. The bar runs from the excess to its 95% upper bound.")
svg.text(18, 66, "A plant of the .4 share would stand at 5.7% to 5.8%. Both upper bounds fall below it.")
left, top, width, height = 80, 110, 560, 300
xmap, ymap = g.axes(svg, left, top, width, height, (.5, 2.5), (0, 8), "reading (Currier B)", "excess of C over the size-permuted null (%)",
                    xfmt=lambda v: dict(zip((1, 2), names)).get(v, ""), yfmt=lambda v: f"{v:.0f}")
for i, n in enumerate(names, 1):
    c = cells[n]; s = c["score"]; x = xmap(i)
    svg.line(x, ymap(100 * s["excess"]), x, ymap(100 * s["upper"]), g.SERIES[0], 3)
    g.marker(svg, "circle", x, ymap(100 * s["excess"]), g.SERIES[0], f"{n} real: {100 * s['excess']:.2f}%, p = {s['p']:.3f}")
    g.marker(svg, "diamond", x + 24, ymap(100 * c["plant_excess"]), g.SERIES[1], f"{n} plant: {100 * c['plant_excess']:.2f}%")
g.callout(svg, xmap(1), ymap(100 * cells["ZL3b"]["score"]["excess"]), "ZL3b p = .246", 70, -30)
g.callout(svg, xmap(2), ymap(100 * cells["IT2a"]["score"]["excess"]), "IT2a p = .118", 70, -30)
g.legend(svg, left + width, 92, [("real, with 95% upper bound", g.SERIES[0]), ("homing plant at the .4 share", g.SERIES[1])])
bottom = g.footnote(svg, ["ZL3b-n, IT2a-n, Currier B, pages with two paragraphs of 10 words", "t977_par.py · Random(f'977:{label}')"],
                    g.host_specs(), [], top + height + 40, "https://github.com/nmoinvaz/voynich-log")
(out / "t977.svg").write_text(svg.finish(bottom))
print("| Reading | excess | upper | plant | p | call |\n|---|---:|---:|---:|---:|---|")
for n in names:
    c = cells[n]; s = c["score"]
    print(f"| {n} | {100 * s['excess']:.2f}% | {100 * s['upper']:.2f}% | {100 * c['plant_excess']:.2f}% | {s['p']:.3f} | {c['call']} |")
