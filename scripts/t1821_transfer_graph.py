"""T1821 part A: letters right on the fit part and the held-out part, per seed, against the held-out bar and the shuffled-key null."""
import json
import platform
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t1821"
res = json.loads((out / "transfer.json").read_text())
seeds = {int(s): v for s, v in res["per_seed"].items()}
kept, bar_ratio, null = res["kept"]["seed"], res["bars"]["held_to_fit_ratio"], res["N3_shuffled_key_held_acc"]
bar = bar_ratio * res["kept"]["fit"]["acc_all"]

svg = g.Svg(760)
svg.text(18, 26, "A fixed key reads the unseen 20% as well as the 80% it was fit on", 17, g.INK, weight="bold")
svg.text(18, 48, f"Tune cipher, blind: {res['fit_words']:,} fit words, {res['held_words']:,} held-out words, 12 restarts per seed. Seed {kept} has the highest joint.")
svg.text(18, 66, "The key is not changed by the held-out text. Letters count where the word's split is the true split.")
left, top, width, height = 70, 112, 600, 300
xmap, ymap = g.axes(svg, left, top, width, height, (.5, 3.5), (0, 1.0), "fit seed (best of its 12 restarts)",
                    "share of letters right (T587 metric)", xfmt=lambda v: f"{v:.0f}" if abs(v - round(v)) < 1e-9 else "", yfmt=lambda v: f"{v:.1f}")
for y, label in ((bar, f"held-out bar: .8 of the kept fit, {bar:.3f}"), (null, f"shuffled-key null, {null:.3f}")):
    svg.add(f'<line x1="{left}" y1="{ymap(y):.1f}" x2="{left + width}" y2="{ymap(y):.1f}" stroke="{g.INK}" stroke-width="1.5" stroke-dasharray="6 4"/>')
    svg.text(left + 8, ymap(y) - 6, label, size=11, fill=g.INK)
for s, v in seeds.items():
    g.marker(svg, "circle", xmap(s) - 8, ymap(v["fit"]["acc_all"]), g.SERIES[0], f"seed {s} fit part: {v['fit']['acc_all']:.4f}")
    g.marker(svg, "square", xmap(s) + 8, ymap(v["held"]["acc_all"]), g.SERIES[1], f"seed {s} held-out part: {v['held']['acc_all']:.4f}")
g.callout(svg, xmap(kept) + 8, ymap(seeds[kept]["held"]["acc_all"]), f"kept seed {kept}: held-out {seeds[kept]['held']['acc_all']:.3f}", 40, 70)
g.better_hint(svg, left, top, width, height, "right", label="more letters")
svg.add(f'<text x="{left + width}" y="94" font-size="11" text-anchor="end">'
        f'<tspan fill="{g.SERIES[0]}" font-size="13">●</tspan><tspan dx="5" fill="{g.INK}">fit part</tspan>'
        f'<tspan dx="16" fill="{g.SERIES[1]}" font-size="13">■</tspan><tspan dx="5" fill="{g.INK}">held-out part</tspan></text>')
bottom = g.footnote(svg, ["gibbs_t1801, T0 5, 1,000 annealing sweeps", "transfer.json", f"Python {platform.python_version()}"],
                    g.host_specs(), [], top + height + 40, "https://github.com/nmoinvaz/voynich-log")
(out / "transfer.svg").write_text(svg.finish(bottom))
print("| Seed | Joint | Fit | Held-out | Held-out / fit |\n|---:|---:|---:|---:|---:|")
for s, v in seeds.items():
    print(f"| {s} | {v['joint']:,.1f} | {v['fit']['acc_all']:.4f} | {v['held']['acc_all']:.4f} | {v['ratio']:.4f} |")
