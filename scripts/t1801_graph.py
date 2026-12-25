"""T1801: letters recovered against joint log-probability, for round 1's positive control and every round 2 restart."""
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

runs = [(label, [json.loads(line) for line in (out / "round2" / f"{name}.jsonl").read_text().splitlines()])
        for name, label in (("check2", "check 2"), ("check3", "check 3"), ("blind", "blind"))]
found = [sum(r["acc"] > .5 for r in rows) for _, rows in runs]
short = min(max(r["joint"] for r in rows) - r["joint"] for _, rows in runs for r in rows if r["acc"] <= .5)

svg = g.Svg(760)
svg.text(18, 26, "With swaps, the best restart reads the text", 17, g.INK, weight="bold")
svg.text(18, 48, f"Restarts that read it: {found[0]}, {found[1]} and {found[2]} of 12 (check 2, check 3, blind). "
                 f"The others end at least {short:,.0f} nats lower.")
svg.text(18, 66, "Round 2, solver seeds 3, 4 and 5. The result is the restart with the highest joint.")
xmap, ymap = g.axes(svg, left, top, width, height, (-2, 50), (-.05, 1.08),
                    "joint below the highest of its problem (thousands of nats)", "share of letters recovered",
                    xfmt=lambda v: f"{v:.0f}", yfmt=lambda v: f"{v:.1f}")
points = []
for i, (label, rows) in enumerate(runs):
    top_joint = max(r["joint"] for r in rows)
    points += [(xmap((top_joint - r["joint"]) / 1000), ymap(r["acc"]), i, label, r) for r in rows]
# Restarts that agree on a reading sit on one point, so each problem's successes are one marker.
for i, (label, rows) in enumerate(runs):
    hits = [(x, y, r) for x, y, k, _, r in points if k == i and r["acc"] > .5]
    for x, y, k, _, r in points:
        if k == i and r["acc"] <= .5:
            g.marker(svg, shapes[i], x, y, g.SERIES[i], f"{label}, seed {r['seed']} restart {r['restart']}: joint {r['joint']:,.1f}, {r['acc']:.4f} recovered")
    x, y, r = max(hits, key=lambda h: h[2]["joint"])
    g.marker(svg, shapes[i], x + (-7, 7, 0)[i], y, g.SERIES[i], f"{label}: {len(hits)} restarts, {r['acc']:.4f} recovered")
svg.text(xmap(0) + 18, ymap(1) + 4, f"{found[0]} check 2 and {found[1]} check 3 restarts", size=11, fill=g.INK)
blind = max(runs[2][1], key=lambda r: r["joint"])
g.callout(svg, xmap(0), ymap(blind["acc"]), f"blind result, 1 restart: {blind['acc']:.3f}", 40, 56)
g.better_hint(svg, left, top, width, height, "right", label="more letters")
svg.add(f'<text x="{left + width}" y="94" font-size="11" text-anchor="end">' + "".join(
    f'<tspan dx="{16 if i else 0}" fill="{g.SERIES[i]}" font-size="13">{mark}</tspan>'
    f'<tspan dx="5" fill="{g.INK}">{label}</tspan>' for i, (mark, (label, _)) in enumerate(zip("●■◆", runs))) + "</text>")
bottom = g.footnote(svg, ["gibbs_t1801 with swaps, T0 5, 1,000 annealing sweeps", "round2/*.jsonl", f"Python {platform.python_version()}"],
                    g.host_specs(), [], top + height + 40, "https://github.com/nmoinvaz/voynich-log")
(out / "round2" / "t1801_round2.svg").write_text(svg.finish(bottom))
print("\n| Problem | Seed | Restart | Joint | Letters recovered |\n|---|---:|---:|---:|---:|")
for label, rows in runs:
    for r in rows:
        print(f"| {label} | {r['seed']} | {r['restart']} | {r['joint']:,.1f} | {r['acc']:.4f} |")
