"""T800: the two filed statistics, and the end contrast against non-final lines with as many words."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t800"
score, after, gate = (json.loads((out / f"{n}.json").read_text()) for n in ("score", "after", "gate"))
texts = {"ZL": "ZL3b", "IT": "IT2a", "Timm": "Timm's generator"}
plant = gate["files"]["ZL"]["arms"][0]["mean_effect"]
panels = (("A: the whole last line against its paragraph (filed)", plant["A"],
           {k: (v["A"]["effect"], v["A"]["se"]) for k, v in score["scores"].items()}),
          ("B: second half minus first, last lines against all others (filed)", plant["B"],
           {k: (v["B"]["effect"], v["B"]["se"]) for k, v in score["scores"].items()}),
          ("B against other lines with the same word count (after seeing the score)", None,
           {k: (v["fitted"]["same_word_count"]["effect"], v["fitted"]["same_word_count"]["se"])
            for k, v in after.items()}))

left, right, low, high, row = 190, 700, -12, 16, 28
x = lambda v: left + (v - low) / (high - low) * (right - left)
top, gap = 92, 34
bottom = top + len(panels) * (len(texts) * row + gap) - 8

svg = g.Svg(760)
svg.text(18, 26, "The end tilt on last lines halves against lines as long", 18, g.INK, weight="bold")
svg.text(18, 50, "Extra share of words within one edit of a word above (points), with 95% intervals.")
svg.text(18, 68, "The dashed line is what planted end copies give on ZL3b.")
for v in range(low, high + 1, 4):
    svg.line(x(v), top, x(v), bottom, g.INK_SOFT if v == 0 else g.GRID, 1)
    svg.text(x(v), bottom + 18, f"{v:+d}" if v else "0", 11, g.INK_SOFT, "middle", tabular=True)
svg.text((left + right) / 2, bottom + 38, "excess on last lines (percentage points)", 12, g.INK, "middle")
y = top
for title, planted, values in panels:
    svg.text(18, y + 14, title, 12, g.INK, weight="bold")
    y += gap
    if planted is not None:
        svg.add(f'<line x1="{x(100 * planted):.1f}" y1="{y - 12}" x2="{x(100 * planted):.1f}" '
                f'y2="{y + row * len(texts) - 14}" stroke="{g.INK}" stroke-width="1.5" stroke-dasharray="4 3"/>')
    for i, (key, name) in enumerate(texts.items()):
        effect, se = (100 * v for v in values[key])
        color, cy = g.SERIES[i], y + row * i
        svg.text(left - 10, cy + 4, name, 12, g.INK, "end")
        lo, hi = max(low, effect - 1.96 * se), min(high, effect + 1.96 * se)
        svg.line(x(lo), cy, x(hi), cy, color, 2)
        g.marker(svg, "circle", x(effect), cy, color, f"{name}: {effect:+.1f} points")
        svg.text(right + 10, cy + 4, f"{effect:+.1f}", 12, g.INK, tabular=True)
    y += row * len(texts)
height = g.footnote(svg, ["ZL3b-n, IT2a-n, Timm", "t800_*.py · Random(800)"],
                    g.host_specs(), ["The third panel was chosen after the score. Intervals are cut at the plot's edges."],
                    bottom + 52, "https://github.com/nmoinvaz/voynich-log")
(out / "t800.svg").write_text(svg.finish(height))
print("| Panel | " + " | ".join(texts.values()) + " |\n|---|" + "---:|" * len(texts))
for title, _, values in panels:
    print(f"| {title} | " + " | ".join(f"{100 * values[k][0]:+.1f}" for k in texts) + " |")
