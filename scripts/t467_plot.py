"""Graph of the T467 grid on Voynich A. Usage: t467_plot.py results/t467/t467.json results/t455/t455.json OUT.svg"""
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent))
from data_graphs import (SERIES, INK, INK_SOFT, Svg, axes, better_hint, callout, caption,  # noqa: E402
                         footnote, legend, marker)

S, J = (.2, .4, .6, .8), (0, .25, .5, 1.0)
SHAPES = ("circle", "square", "diamond", "triangle")
d, old = json.load(open(sys.argv[1])), json.load(open(sys.argv[2]))
W, H, Y, TIMM = 940, 270, 92, 7
svg = Svg(W)
svg.text(16, 24, "T467: the table walk with a junction habit, grid on Voynich A", size=15, fill=INK, weight="bold")
legend(svg, W - 16, 24, [(f"s = {s}", SERIES[i]) for i, s in enumerate(S)])
print("move s j median seeds")
for p, (move, title) in enumerate((("jump", "Finger moves to any row"), ("slide", "Finger slides 1-10 rows"))):
    x = 60 + p * 460
    caption(svg, x - 44, 52, title, "median of 5 seeds, bar = range; j = 0 is T455")
    xm, ym = axes(svg, x, Y, 390, H, (-.1, 1.1), (2, 10), "j, chance the chart sets the prefix finger",
                  "traits missed (of 12)", xfmt=lambda v: f"{v:g}", yfmt=lambda v: f"{v:.0f}")
    for v, label in ((TIMM, "Timm 7"), (3, "favored at 3 or fewer (rule is on B)")):
        svg.add(f'<line x1="{x}" x2="{x + 390}" y1="{ym(v):.1f}" y2="{ym(v):.1f}" stroke="{INK_SOFT}" '
                f'stroke-width="1" stroke-dasharray="4 3"/>')
        svg.text(x + 8, ym(v) - 4, label, size=10)
    for i, s in enumerate(S):
        pts = []
        for j in J:
            key = f"A_s{int(s * 10):02d}_{move}"
            g = old["grid"][key] if not j else d["grid"][f"{key}_j{int(j * 100):03d}"]
            px = xm(j) + (i - 1.5) * 7; pts.append((px, ym(g["median"]), g))
            print(move, s, j, g["median"], g["seeds"])
        for px, _, g in pts: svg.line(px, ym(min(g["seeds"])), px, ym(max(g["seeds"])), SERIES[i], 1.5)
        svg.add(f'<polyline points="{" ".join(f"{a:.1f},{b:.1f}" for a, b, _ in pts)}" fill="none" stroke="{SERIES[i]}" stroke-width="2"/>')
        for j, (px, py, g) in zip(J, pts):
            marker(svg, SHAPES[i], px, py, SERIES[i], f"s {s}, j {j}, {move}: missed {g['seeds']}")
    c = d["chosen"]
    if c["move"] == move:
        i = S.index(c["s"])
        callout(svg, xm(c["j"]) + (i - 1.5) * 7, ym(d["grid"][f"A_s{int(c['s'] * 10):02d}_{move}_j{int(c['j'] * 100):03d}"]["median"]),
                f"chosen; {d['heldout']['median']} on held-out B", dx=-30, dy=56)
    if p: better_hint(svg, x, Y, 390, H, "inside", label="better", reverse=True)
h = footnote(svg, ["scripts/t467_walk_junction.py", "T448 12-trait harness", "j = 0 from T455"], "", [], Y + H + 44,
             "https://github.com/nmoinvaz/voynich-log")
Path(sys.argv[3]).write_text(svg.finish(h))
