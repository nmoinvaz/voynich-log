"""T1815: letters recovered against joint log-probability, one panel per cipher, every restart."""
import json
import platform
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t1815"
rows = [json.loads(line) for line in (out / "scored.jsonl").read_text().splitlines()]
summary = json.loads((out / "summary.json").read_text())
ciphers = sorted({r["cipher"] for r in rows})

svg = g.Svg(760)
svg.text(18, 26, f"The blind read holds on {summary['read']} of {summary['sound_ciphers']} new ciphers", 17, g.INK, weight="bold")
svg.text(18, 48, "24 restarts per cipher, 1,000 annealing sweeps each. The result is the restart with the highest joint (square);")
svg.text(18, 66, "a cipher is read when that restart recovers at least .80 of its letters (dashed line). Restarts that read share its point.")
cols, pw, ph, gx, gy, left, top = 2, 290, 150, 70, 62, 62, 112
for i, c in enumerate(ciphers):
    mine = [r for r in rows if r["cipher"] == c]
    x0, y0 = left + (i % cols) * (pw + gx), top + (i // cols) * (ph + gy)
    lo, hi = min(r["joint"] for r in mine) / 1000, max(r["joint"] for r in mine) / 1000
    pad = max((hi - lo) * .08, .5)
    xmap, ymap = g.axes(svg, x0, y0, pw, ph, (lo - pad, hi + pad), (-.05, 1.08), "joint (thousands of nats)", "letters recovered",
                        xfmt=lambda v: f"{v:.0f}", yfmt=lambda v: f"{v:.1f}")
    svg.add(f'<line x1="{x0}" y1="{ymap(.8):.1f}" x2="{x0 + pw}" y2="{ymap(.8):.1f}" stroke="{g.INK}" stroke-width="1" stroke-dasharray="6 4"/>')
    svg.text(x0, y0 - 8, f"{c[1:]}: {sum(r['acc'] >= .5 for r in mine)} of {len(mine)} restarts read at least .5", 12, g.INK, weight="bold")
    for r in mine:
        if not r["kept"]:
            g.marker(svg, "circle", xmap(r["joint"] / 1000), ymap(r["acc"]), g.SERIES[0],
                     f"seed {r['seed']} restart {r['restart']}: joint {r['joint']:,.1f}, {r['acc']:.4f} recovered")
    k = next(r for r in mine if r["kept"])
    g.marker(svg, "square", xmap(k["joint"] / 1000), ymap(k["acc"]), g.SERIES[1],
             f"kept: seed {k['seed']} restart {k['restart']}: joint {k['joint']:,.1f}, {k['acc']:.4f} recovered")
    g.callout(svg, xmap(k["joint"] / 1000), ymap(k["acc"]), f"kept {k['acc']:.3f}", -40 if k["joint"] / 1000 > (lo + hi) / 2 else 40, 28 if k["acc"] < .5 else -22)
bottom = g.footnote(svg, ["gibbs_t1801, T0 5, 1,000 annealing sweeps, 10 swaps", "scored.jsonl", f"Python {platform.python_version()}"],
                    g.host_specs(), [], top + 3 * (ph + gy) + 8, "https://github.com/nmoinvaz/voynich-log")
(out / "t1815.svg").write_text(svg.finish(bottom))
print("| Cipher | Restart reading >= .5 | Kept letters | Kept joint |\n|---|---:|---:|---:|")
for c in ciphers:
    mine = [r for r in rows if r["cipher"] == c]
    k = next(r for r in mine if r["kept"])
    print(f"| {c} | {sum(r['acc'] >= .5 for r in mine)} of {len(mine)} | {k['acc']:.4f} | {k['joint']:,.1f} |")
