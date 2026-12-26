"""T1812: letters recovered against joint log-probability for every restart of the three variants."""
import json
import platform
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t1812"
rows = [json.loads(line) for line in (out / "rows.jsonl").read_text().splitlines()]
summary = json.loads((out / "summary.json").read_text())
variants, shapes = list(summary), ["circle", "square", "diamond"]
top_joint = max(r["joint"] for r in rows)
behind = [(top_joint - r["joint"]) / 1000 for r in rows]

svg = g.Svg(760)
svg.text(18, 26, "Blind restarts that read the tune cipher, by variant", 17, g.INK, weight="bold")
counts = ", ".join(f"{v} {summary[v]['successes']} of {summary[v]['restarts']}" for v in variants)
svg.text(18, 48, f"Restarts reading at least half the letters: {counts}.")
svg.text(18, 66, "Same seeds 6 to 11 for each variant; blind splits, 34,397 letters; CPU per restart within 4% of base.")
left, top, width, height = 70, 112, 640, 300
xmap, ymap = g.axes(svg, left, top, width, height, (-2, max(behind) * 1.05 + 1), (-.05, 1.08),
                    "joint below the best restart (thousands of nats)", "share of letters recovered",
                    xfmt=lambda v: f"{v:.0f}", yfmt=lambda v: f"{v:.1f}")
svg.add(f'<line x1="{left}" y1="{ymap(.5):.1f}" x2="{left + width}" y2="{ymap(.5):.1f}" stroke="{g.INK}" '
        f'stroke-width="1.5" stroke-dasharray="6 4"/>')
svg.text(left + width - 8, ymap(.5) - 6, "success: 0.5", size=11, fill=g.INK, anchor="end")
for r, d in zip(rows, behind):
    i = variants.index(r["variant"])
    g.marker(svg, shapes[i], xmap(d) + (i - 1) * 4, ymap(r["acc"]), g.SERIES[i],
             f"{r['variant']}, seed {r['seed']} restart {r['restart']}: joint {r['joint']:,.1f}, {r['acc']:.4f} recovered")
best = max(rows, key=lambda r: r["joint"])
g.callout(svg, xmap(0), ymap(best["acc"]), f"highest joint ({best['variant']}): {best['acc']:.3f}", 40, 40)
g.better_hint(svg, left, top, width, height, "right", label="more letters")
svg.add(f'<text x="{left + width}" y="94" font-size="11" text-anchor="end">' + "".join(
    f'<tspan dx="{16 if i else 0}" fill="{g.SERIES[i]}" font-size="13">{mark}</tspan>'
    f'<tspan dx="5" fill="{g.INK}">{v}</tspan>' for i, (mark, v) in enumerate(zip("●■◆", variants))) + "</text>")
bottom = g.footnote(svg, ["gibbs_t1812", "results/t1812/rows.jsonl", f"Python {platform.python_version()}"],
                    g.host_specs(), ["shared machine under load"], top + height + 40, "https://github.com/nmoinvaz/voynich-log")
(out / "t1812.svg").write_text(svg.finish(bottom))
print("| Variant | Seed | Restart | Joint | Letters recovered |\n|---|---:|---:|---:|---:|")
for r in rows:
    print(f"| {r['variant']} | {r['seed']} | {r['restart']} | {r['joint']:,.1f} | {r['acc']:.4f} |")
