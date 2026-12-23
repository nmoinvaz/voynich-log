"""T1253: z of the top Voynich A+B glyph pairs against T378's free-variant bar, from the replayed files."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g
from t1253_compare_data import parse, AB

D = Path(__file__).resolve().parents[1] / "results/t1253"
PAIRS = ["k/t", "l/r", "ch/sh", "ckh/cth"]
series = []
for i, (name, shape, bar) in enumerate((("ZL3b-n", "circle", "6.9"), ("IT2a-n", "square", "7.2"))):
    cells, _, other = parse(D / f"replay/t378_{name}.md")
    assert f"z >= {bar} " in other["rule"]
    series.append((name, shape, g.SERIES[i], float(bar), [float(cells[AB, p][2]) for p in PAIRS]))
planted = float(parse(D / "replay/t378_ZL3b-n.md")[0]["Latin, u written V at random", "V/u"][2])

svg = g.Svg(760)
svg.text(18, 26, "k/t clears the free-variant bar in ZL, not in IT2a", 17, g.INK, weight="bold")
svg.text(18, 48, "How alike the contexts of one-glyph minimal word pairs are, per glyph pair, Currier A and B together.")
svg.text(18, 66, "Each dashed line is that file's bar: plain Latin's best natural pair + 2. The replay equals T378 exactly.")
left, top, width, height = 80, 110, 640, 300
xmap, ymap = g.axes(svg, left, top, width, height, (.5, 4.5), (0, 11), "glyph pair swapped",
                    "z of context similarity (higher is more alike)",
                    xfmt=lambda v: PAIRS[int(v) - 1] if v == int(v) else "", yfmt=lambda v: f"{v:.0f}")
for i, (name, _, color, bar, _) in enumerate(series):
    svg.add(f'<line x1="{left}" y1="{ymap(bar):.1f}" x2="{left + width}" y2="{ymap(bar):.1f}" '
            f'stroke="{color}" stroke-width="1.5" stroke-dasharray="5 4"/>')
    svg.text(left + width - 4, ymap(bar) + (14 if i == 0 else -6), f"{name} bar {bar}", size=11, anchor="end")
svg.add(f'<line x1="{left}" y1="{ymap(planted):.1f}" x2="{left + width}" y2="{ymap(planted):.1f}" '
        f'stroke="{g.SERIES[-1]}" stroke-width="1.5" stroke-dasharray="2 3"/>')
svg.text(left + width - 4, ymap(planted) - 6, f"planted u/V in Latin, {planted}", size=11, anchor="end")
for i, (name, shape, color, _, zs) in enumerate(series):
    for k, z in enumerate(zs):
        x = xmap(k + 1 + (-.09 if i == 0 else .09))
        g.marker(svg, shape, x, ymap(z), color, f"{name} {PAIRS[k]}: z {z}")
        svg.text(x + (-9 if i == 0 else 9), ymap(z) + 4, f"{z}", size=11, anchor="end" if i == 0 else "start", tabular=True)
g.better_hint(svg, left, top, width, height, "right", label="more alike")
g.legend(svg, left + width, 92, [(name, color) for name, _, color, _, _ in series])
bottom = g.footnote(svg, ["ZL3b-n, IT2a-n", "t378_allographs.py at a5d08a0d, Random(378)"], g.host_specs(), [],
                    top + height + 40, "https://github.com/nmoinvaz/voynich-log")
(D / "t378_replay.svg").write_text(svg.finish(bottom))
print("| Glyph pair | ZL3b-n z | IT2a-n z |\n|---|---:|---:|")
for k, p in enumerate(PAIRS): print(f"| {p} | {series[0][4][k]} | {series[1][4][k]} |")
