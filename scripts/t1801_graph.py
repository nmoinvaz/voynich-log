"""T1801: letters recovered against joint log-probability for the 12 restarts of the positive control."""
import json
import platform
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t1801"
rows = [json.loads(line) for line in (out / "check2.jsonl").read_text().splitlines()]

svg = g.Svg(760)
svg.text(18, 26, "The positive control fails: one restart in twelve finds the key", 17, g.INK, weight="bold")
svg.text(18, 48, "One-to-one substitution, 34,397 letters, 4 restarts per seed. Each seed keeps its highest joint;")
svg.text(18, 66, "seed 0 decides and keeps a state with 1.6% of the letters right.")
left, top, width, height = 70, 112, 640, 300
xmap, ymap = g.axes(svg, left, top, width, height, (-130, -70), (-.05, 1.08), "joint log-probability (thousands of nats)",
                    "share of letters recovered", xfmt=lambda v: f"{v:.0f}", yfmt=lambda v: f"{v:.1f}")
svg.add(f'<line x1="{left}" y1="{ymap(.95):.1f}" x2="{left + width}" y2="{ymap(.95):.1f}" stroke="{g.INK}" '
        f'stroke-width="1.5" stroke-dasharray="6 4"/>')
svg.text(left + 8, ymap(.95) - 6, "pass bar 0.95", size=11, fill=g.INK)
shapes = ["circle", "square", "diamond"]
for r in rows:
    g.marker(svg, shapes[r["seed"]], xmap(r["joint"] / 1000), ymap(r["acc"]), g.SERIES[r["seed"]],
             f"seed {r['seed']} restart {r['restart']}: joint {r['joint']:,.1f}, {r['acc']:.4f} recovered")
pick = next(r for r in rows if r["seed"] == 0 and r["picked"])
key = max(rows, key=lambda r: r["joint"])
g.callout(svg, xmap(pick["joint"] / 1000), ymap(pick["acc"]), f"seed 0's choice: {pick['acc']:.3f}", 30, -70)
g.callout(svg, xmap(key["joint"] / 1000), ymap(key["acc"]), f"the key (seed {key['seed']}): {key['acc']:.3f}", -34, 44)
g.better_hint(svg, left, top, width, height, "right", label="more letters")
svg.add(f'<text x="{left + width}" y="94" font-size="11" text-anchor="end">' + "".join(
    f'<tspan dx="{16 if i else 0}" fill="{g.SERIES[i]}" font-size="13">{mark}</tspan>'
    f'<tspan dx="5" fill="{g.INK}">seed {i}</tspan>' for i, mark in enumerate("●■◆")) + "</text>")
bottom = g.footnote(svg, ["gibbs_t1801, T0 5, 1,000 annealing sweeps", "check2.jsonl", f"Python {platform.python_version()}"],
                    g.host_specs(), [], top + height + 40, "https://github.com/nmoinvaz/voynich-log")
(out / "t1801.svg").write_text(svg.finish(bottom))
print("| Seed | Restart | Kept | Joint | Letters recovered |\n|---:|---:|---|---:|---:|")
for r in rows:
    print(f"| {r['seed']} | {r['restart']} | {'yes' if r['picked'] else ''} | {r['joint']:,.1f} | {r['acc']:.4f} |")
