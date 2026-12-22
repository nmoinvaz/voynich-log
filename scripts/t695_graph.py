"""Draw D per seed for each generator against the Voynich bands."""
from pathlib import Path
from statistics import median
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

root = Path(__file__).resolve().parents[1] / "results/t695"
texts = json.loads((root / "scores.json").read_text())["texts"]
voynich = json.loads((root / "controls.json").read_text())["voynich"]
pick = lambda group, hand, seeds: [(s, texts[f"{group}|{hand}|{s}"]["d"]) for s in seeds]
rows = [("Voynich ZL, A", 0, None), ("Pair (T595), A", 0, pick("pair", "A", range(980, 985))),
        ("Arm c (T649), A", 0, pick("arm c", "A", range(980, 985))),
        ("Voynich ZL, B", 1, None), ("Pair (T595), B", 1, pick("pair", "B", range(980, 985))),
        ("Arm c (T649), B", 1, pick("arm c", "B", range(980, 985))),
        ("Timm, own paragraphs", 2, pick("Timm, own paragraphs", "—", (19, 1, 2, 3)))]
colors, shapes = [g.SERIES[0], g.SERIES[1], g.SERIES[2]], ["circle", "square", "diamond"]
bands = [(.011 - .1, .011 + .1), (-.245 * 1.2, -.245 * .8)]

svg = g.Svg(900)
svg.text(16, 26, "No generator ends B's lines as the Voynich does", 17, g.INK, weight="bold")
svg.text(16, 47, "D: a continuing line's last word against its other words. Dots are seeds, ticks their median.")
g.legend(svg, 868, 72, [("A", colors[0]), ("B", colors[1]), ("No hands (Timm)", colors[2])])
x0, y0, width, step = 180, 104, 580, 36
height = step * len(rows)
x, y = g.axes(svg, x0, y0, width, height, (-.5, .4), (.5, len(rows) + .5),
              "Last length minus mean of other lengths (text SDs)", "Text",
              xfmt=lambda v: f"{v:+.1f}" if abs(v) > 1e-8 else "0", yfmt=lambda v: " " * 40)
svg.line(x(0), y0, x(0), y0 + height, g.INK_SOFT, 1.3)
svg.text(875, y0 - 8, "Median D", 11, g.INK, "end", "bold")
print("| Text | Median D | Lowest | Highest |\n|---|---:|---:|---:|")
for i, (name, hand, values) in enumerate(rows):
    cy = y(len(rows) - i)
    svg.text(x0 - 9, cy + 4, name, 11, g.INK, "end")
    if values is None:
        v = voynich["ZL3b-" + "AB"[hand]]
        lo, hi = bands[hand]
        svg.add(f'<rect x="{x(lo):.1f}" y="{cy - 14:.1f}" width="{x(hi) - x(lo):.1f}" height="{step * 3 - 8}" '
                f'fill="{colors[hand]}" fill-opacity="0.14"/>')
        svg.text((x(lo) + x(hi)) / 2, cy - 18, f"{'AB'[hand]} band", 10, g.INK, "middle")
        center, low, high = v["d"], v["low"], v["high"]
        svg.line(x(low), cy, x(high), cy, colors[hand], 2)
        g.marker(svg, shapes[hand], x(center), cy, colors[hand], f"{name} · {center:+.3f} ({low:+.3f} to {high:+.3f})")
    else:
        center, low, high = median(d for _, d in values), min(d for _, d in values), max(d for _, d in values)
        for seed, d in values:
            g.marker(svg, shapes[hand], x(d), cy, colors[hand], f"{name} · seed {seed} · {d:+.3f}")
        svg.line(x(center), cy - 10, x(center), cy + 10, g.INK, 2)
    svg.text(875, cy + 4, f"{center:+.3f}", 11, g.INK, "end", tabular=True)
    print(f"| {name} | {center:+.3f} | {low:+.3f} | {high:+.3f} |")
h = g.footnote(svg, ["T595, T649 (da372be9), T458 port", "t695_run.py"], g.host_specs(),
               ["Voynich bars are 95% page intervals; generator ranges are over seeds."],
               y0 + height + 56, "https://github.com/nmoinvaz/voynich-log")
(root / "t695.svg").write_text(svg.finish(h))
