"""T1800 check 3 graph: time per move of each solver_obj variant against solver_t844.

Usage: t1800_plot.py CHECK3.json CHECK3.log OUT.svg"""
import json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as G  # noqa: E402

VARIANTS = ("none", "current", "llr", "chan", "both")
LABELS = ("no option", "current", "llr", "chan", "both")
CONFIGS = ("plain", "temper", "joint")


def change(ratio):
    """Change of time per move, percent, from a speed ratio."""
    return (1 / ratio - 1) * 100


data = json.loads(Path(sys.argv[1]).read_text())
loads = [float(x) for x in re.findall(r"load (\d+\.\d+)", Path(sys.argv[2]).read_text())]
rows = {(r["config"], r["variant"]): r for r in data["rows"]}
bars = (change(1.15), change(.85))
lo = min(bars[0], *(change(r["high"]) for r in rows.values())) - 3
hi = max(bars[1], *(change(r["low"]) for r in rows.values())) + 3

svg = G.Svg(760)
top = G.caption(svg, 16, 24, "Check 3: time per move against solver_t844",
                "Median of 5 rounds, whiskers span the rounds. CPU time, 4 restarts of 200,000 moves. Dashed lines: the plan's bars.")
x, y, w, h = 84, top + 12, 610, 300
G.legend(svg, x + w, top - 4, [(c, G.SERIES[i]) for i, c in enumerate(CONFIGS)])
xmap, ymap = G.axes(svg, x, y, w, h, (-.5, 4.5), (lo, hi), "objective", "time per move vs solver_t844 (%), lower is faster",
                    xfmt=lambda v: LABELS[round(v)], yfmt=lambda v: f"{v:+.0f}%" if v else "0%")
for v, label in zip((*bars, 0), ("bar: speed 1.15", "bar: speed 0.85", "")):
    svg.add(f'<line x1="{x}" y1="{ymap(v):.1f}" x2="{x + w}" y2="{ymap(v):.1f}" stroke="{G.INK_SOFT}" stroke-width="1" '
            f'stroke-dasharray="{"6 4" if label else "1 3"}"/>')
    if label:
        svg.text(x + 6, ymap(v) - 5, label, size=10)

print("config  variant    time change   low     high    speed ratio")
for i, config in enumerate(CONFIGS):
    for k, variant in enumerate(VARIANTS):
        r = rows[config, variant]
        px = xmap(k + (i - 1) * .2)
        t, a, b = change(r["ratio"]), change(r["high"]), change(r["low"])
        svg.line(px, ymap(a), px, ymap(b), G.SERIES[i], 1.5)
        G.marker(svg, G.SHAPES[0], px, ymap(t), G.SERIES[i], f"{config} {LABELS[k]}: {t:+.1f}% (rounds {a:+.1f}% to {b:+.1f}%)")
        print(f"{config:<7} {variant:<10} {t:+7.1f}%  {a:+7.1f}% {b:+7.1f}%  {r['ratio']:.3f}")

worst = max(rows, key=lambda key: change(rows[key]["ratio"]))
t = change(rows[worst]["ratio"])
px = xmap(VARIANTS.index(worst[1]) + (CONFIGS.index(worst[0]) - 1) * .2)
G.callout(svg, px, ymap(t), f"largest: {t:+.1f}% ({worst[0]}, {worst[1]})", dx=-40, dy=-44)
G.better_hint(svg, x, y, w, h, "right", label="faster", reverse=True)
warnings = [f"load {min(loads):.0f} to {max(loads):.0f} on 18 CPUs during timing"] if loads else []
height = G.footnote(svg, ["solver_obj at e2606b22b", "solver_t844 at d181dba7"], G.host_specs(), warnings, y + h + 40,
                    "https://github.com/nmoinvaz/voynich-log")
Path(sys.argv[3]).write_text(svg.finish(height))
