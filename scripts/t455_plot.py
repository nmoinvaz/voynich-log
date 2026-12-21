"""Graph of the T455 grid on Voynich A. Usage: t455_plot.py results/t455/t455.json OUT.svg"""
import json, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from data_graphs import (SERIES, INK, INK_SOFT, Svg, axes, better_hint, callout, caption,  # noqa: E402
                         footnote, legend, marker)

MOVES = [("step", "step: 1 row", "circle"), ("slide", "slide: 1-10 rows", "square"), ("jump", "jump: any row", "diamond")]
S = (.2, .4, .6, .8)

d = json.load(open(sys.argv[1])); grid = d["grid"]; W, H, Y = 940, 250, 92
target = d["voynich"]["A"]["near"]; timm = 7; zero = d["zero"]["A"]
svg = Svg(W)
svg.text(16, 24, "T455: a finger walking a table of word parts, grid on Voynich A", size=15, fill=INK, weight="bold")
legend(svg, W - 16, 24, [(label, SERIES[i]) for i, (_, label, _) in enumerate(MOVES)])
caption(svg, 16, 52, "Traits missed", "median of 5 seeds, bar = range; lower is better")
caption(svg, 486, 52, "Near-repeat excess", "mean of 5 seeds")
panels = [(60, (2, 10), "traits missed (of 12)", lambda v: f"{v:.0f}"),
          (550, (0, 400), "near-repeat excess (%)", lambda v: f"{v:.0f}")]
for p, (x, yr, ylabel, fmt) in enumerate(panels):
    xm, ym = axes(svg, x, Y, 360, H, (.1, .9), yr, "s, chance a finger stays on its row", ylabel,
                  xfmt=lambda v: f"{v:g}", yfmt=fmt)
    refs = [(timm, "Timm 7"), (zero["median"], f"s = 0 (random row) {zero['median']}")] if p == 0 else \
        [(target * 100, f"Voynich {target:+.1%}")]
    for v, label in refs:
        svg.add(f'<line x1="{x}" x2="{x + 360}" y1="{ym(v):.1f}" y2="{ym(v):.1f}" stroke="{INK_SOFT}" '
                f'stroke-width="1" stroke-dasharray="4 3"/>')
        svg.text(x + 318, ym(v) + (-4 if p == 0 else 12), label, size=10, anchor="end")
    for i, (move, label, shape) in enumerate(MOVES):
        pts = []
        for s in S:
            g = grid[f"A_s{int(s * 10):02d}_{move}"]
            v = g["median"] if p == 0 else statistics.mean(g["near"]) * 100
            px = xm(s) + (i - 1) * 9; pts.append((px, ym(v)))
            if p == 0:
                svg.line(px, ym(min(g["seeds"])), px, ym(max(g["seeds"])), SERIES[i], 1.5)
        svg.add(f'<polyline points="{" ".join(f"{a:.1f},{b:.1f}" for a, b in pts)}" fill="none" stroke="{SERIES[i]}" stroke-width="2"/>')
        for s, (px, py) in zip(S, pts):
            g = grid[f"A_s{int(s * 10):02d}_{move}"]
            marker(svg, shape, px, py, SERIES[i], f"s {s}, {move}: missed {g['seeds']}, near {statistics.mean(g['near']):+.1%}")
    if p == 0:
        c = d["chosen"]; i = [m for m, _, _ in MOVES].index(c["move"])
        callout(svg, xm(c["s"]) + (i - 1) * 9, ym(grid[f"A_s{int(c['s'] * 10):02d}_{c['move']}"]["median"]),
                f"chosen; {d['heldout']['median']} on held-out B", dx=-20, dy=44)
        better_hint(svg, x, Y, 360, H, "inside", label="better", reverse=True)
h = footnote(svg, ["scripts/t455_table_walk.py", "T448 12-trait harness", "Timm generated text"], "", [], Y + H + 40,
             "https://github.com/nmoinvaz/voynich-log")
Path(sys.argv[2]).write_text(svg.finish(h))
for k, g in grid.items():
    print(k, g["median"], g["seeds"], f"{statistics.mean(g['near']):+.1%}")
