"""T829: the tie as more glyphs are held, real against a planted tie spread through the word."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t829"
score, gate, after = (json.loads((out / f"{n}.json").read_text()) for n in ("score", "gate", "after"))
holds = [("first glyph (T806)", "free"), ("and last glyph (rule)", "held"),
         ("and two last glyphs", "two last glyphs held")]
planted = [gate["ZL"]["arms"]["match"]["free"]["D"], gate["ZL"]["arms"]["match"]["held"]["D"],
           after["ZL"]["held"]["D"]]
series = [("ZL, B", [score["B"]["ZL"][k]["D"] for _, k in holds], g.SERIES[0], "circle"),
          ("IT2a, B", [score["B"]["IT"][k]["D"] for _, k in holds], g.SERIES[1], "square"),
          ("planted tie spread through the word, ZL", planted, g.SERIES[-1], "diamond")]
title = {"supported": "B's length tie outlasts the junction, at less than half its size",
         "refuted": "The junction accounts for B's length tie",
         "undecided": "Whether the junction accounts for B's length tie is undecided"}

svg = g.Svg(760)
svg.text(18, 26, title[score["verdict"]], 17, g.INK, weight="bold")
svg.text(18, 48, "Correlation of word length between touching words, over exchanges that keep the glyphs named.")
svg.text(18, 66, "The planted tie shows what holding more glyphs takes from a tie the junction does not make.")
left, top, width, height = 80, 106, 640, 300
xmap, ymap = g.axes(svg, left, top, width, height, (.5, 3.5), (0, .12), "glyphs held in each exchange",
                    "length correlation D (higher is more alike)", xfmt=lambda v: "", yfmt=lambda v: f"{v:.2f}")
for i, (label, _) in enumerate(holds):
    svg.text(xmap(i + 1), top + height + 18, label, anchor="middle")
bar = gate["bar"]
svg.add(f'<line x1="{left}" x2="{left + width}" y1="{ymap(bar):.1f}" y2="{ymap(bar):.1f}" '
        f'stroke="{g.INK_SOFT}" stroke-width="1" stroke-dasharray="5 4"/>')
svg.text(left + width - 6, ymap(bar) + 16, f"rule's bar {bar:.3f}", anchor="end")
for j, (name, values, color, shape) in enumerate(series):
    for i, value in enumerate(values):
        g.marker(svg, shape, xmap(i + 1) + 16 * (j - 1), ymap(value), color,
                 f"{name}, {holds[i][0]}: D {value:+.3f}")
held = score["B"]["ZL"]["held"]
g.callout(svg, xmap(2) - 16, ymap(held["D"]), f"D {held['D']:+.3f}, p = {held['pD']:.3f}", -70, 56)
g.better_hint(svg, left, top, width, height, "right", label="more alike")
g.legend(svg, left + width, 90, [(name, color) for name, _, color, _ in series])
bottom = g.footnote(svg, ["ZL3b-n, IT2a-n, paragraph text", "t829_junction.py · Random(829)"], g.host_specs(),
                    ["The two-glyph plant was added after the score."], top + height + 56,
                    "https://github.com/nmoinvaz/voynich-log")
(out / "t829.svg").write_text(svg.finish(bottom))
print("| Series | " + " | ".join(h for h, _ in holds) + " |\n|---|---:|---:|---:|")
for name, values, _, _ in series:
    print(f"| {name} | " + " | ".join(f"{v:+.3f}" for v in values) + " |")
