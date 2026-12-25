"""T1810 graph: letters recovered against joint per unit, each tune-cipher size beside its matched decoy.

Usage: t1810_graph.py  (reads results/t1810/runs.jsonl, writes results/t1810/restarts.svg)
"""
import json
from pathlib import Path

from data_graphs import INK, INK_SOFT, SERIES, Svg, axes, better_hint, callout, caption, footnote, host_specs, marker

OD = Path(__file__).resolve().parent.parent / "results" / "t1810"
rows = [json.loads(x) for x in (OD / "runs.jsonl").read_text().splitlines()]
by = {}
for r in rows:
    by.setdefault(r["arm"], []).append(r)

DECOY = SERIES[-1]
PANELS = [("Full size, 23,000 words", "Tune cipher and its noisy copy against the line-shuffled decoy",
           [("clean", "circle", SERIES[0]), ("noisy", "square", SERIES[1])], "shuffle"),
          ("Timm size, 10,832 words", "First 10,832 words of the tune cipher against Timm's generator text",
           [("small", "circle", SERIES[0])], "timm")]
W, PW, PH, LEFT, TOP = 980, 390, 300, 66, 86
svg = Svg(W)
svg.text(16, 24, "Only the highest-joint restarts read the tune cipher", size=15, fill=INK)
for x, (shape, color, name) in zip((LEFT, LEFT + 130, LEFT + 260), (("circle", SERIES[0], "clean"), ("square", SERIES[1], "noisy"),
                                                                    (None, DECOY, "decoy's best restart"))):
    if shape:
        marker(svg, shape, x, 46, color, name)
    else:
        svg.add(f'<line x1="{x}" y1="39" x2="{x}" y2="53" stroke="{color}" stroke-width="2" stroke-dasharray="4 3"/>')
    svg.text(x + 10, 50, name, size=11)

for i, (title, sub, series, decoy) in enumerate(PANELS):
    x = LEFT + i * (PW + 96)
    caption(svg, x, TOP - 14, title, sub)
    y = TOP + 16
    bar = max(r["joint_per_unit"] for r in by[decoy])
    got = [r["joint_per_unit"] for name, _, _ in series for r in by[name]] + [bar]
    pad = (max(got) - min(got)) * .06
    xmap, ymap = axes(svg, x, y, PW, PH, (min(got) - pad, max(got) + pad), (0, 1), "joint per letter unit (log probability)",
                      "letters recovered (share)", xfmt=lambda v: f"{v:g}", yfmt=lambda v: f"{v:g}")
    svg.line(x, ymap(.5), x + PW, ymap(.5), INK_SOFT)
    svg.text(x + 4, ymap(.5) - 4, "success: .5", size=10)
    svg.add(f'<line x1="{xmap(bar):.1f}" y1="{y}" x2="{xmap(bar):.1f}" y2="{y + PH}" stroke="{DECOY}" stroke-width="2" '
            f'stroke-dasharray="4 3"><title>{decoy} best {bar:.4f}</title></line>')
    for name, shape, color in series:
        for r in by[name]:
            marker(svg, shape, xmap(r["joint_per_unit"]), ymap(r["acc"]), color,
                   f'{name} seed {r["seed"]} restart {r["restart"]}: {r["joint_per_unit"]:.4f}, {r["acc"]:.4f}')
        best = max(by[name], key=lambda r: r["joint"])
        won = sum(r["success"] for r in by[name])
        callout(svg, xmap(best["joint_per_unit"]), ymap(best["acc"]), f'{name}: {won} of {len(by[name])} succeed',
                dx=-40, dy=-18 if name != "noisy" else 34)
        print(f'{name:8} successes {won:2} of {len(by[name])}  best joint per unit {best["joint_per_unit"]:.4f}  reads {best["acc"]:.4f}')
    print(f'{decoy:8} best joint per unit {bar:.4f}')
    better_hint(svg, x, y, PW, PH, "corner")

height = footnote(svg, ["gibbs_t1801 at round 2's schedule", "scripts/t1810_graph.py"], host_specs(), [], TOP + 16 + PH + 40,
                  repo_url="https://github.com/nmoinvaz/voynich-log")
(OD / "restarts.svg").write_text(svg.finish(height))
print(f"wrote {(OD / 'restarts.svg').name}")
