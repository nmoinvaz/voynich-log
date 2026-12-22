"""T825: the tie with the words above, beside the side-by-side tie and the planted one."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t825"
score, gate = (json.loads((out / f"{n}.json").read_text()) for n in ("score", "gate"))
rows = [("ZL B (rule)", score["ZL B"]), ("IT2a B", score["beside"]["IT2a B"]),
        ("ZL A", score["beside"]["ZL A"]), ("first glyph removed", score["beside"]["ZL B, first glyph removed"]),
        ("one-edit pairs out", score["beside"]["ZL B, pairs within one edit dropped"])]
series = [("near above minus far above (W)", "W", "p", g.SERIES[0], "circle"),
          ("near above alone (V)", "V", "pV", g.SERIES[1], "square")]
side, planted = score["code check"]["tie"], gate["arms"]["column"]["W"]
low = min(-.02, min(min(r["W"], r["V"]) for _, r in rows) - .02)
high = max(.12, side + .02, max(max(r["W"], r["V"]) for _, r in rows) + .02)
title = {"supported": "Words directly above each other lean to the same length",
         "refuted": "A word's length does not follow the words directly above it",
         "undecided": "Whether words follow the length of the words above is undecided"}

svg = g.Svg(760)
svg.text(18, 26, title.get(score["verdict"], "No verdict: the code check failed"), 17, g.INK, weight="bold")
svg.text(18, 48, "Excess correlation of word lengths with the line above, over the same words with other "
                 "lines of the page.")
svg.text(18, 66, "The dashed lines mark the rule's bar and, for scale, the tie with the word to the left.")
left, top, width, height = 80, 106, 640, 300
xmap, ymap = g.axes(svg, left, top, width, height, (.5, len(rows) + .5), (low, high),
                    "reading and control (only the first has a verdict)",
                    "excess correlation (higher is more alike)", xfmt=lambda v: "", yfmt=lambda v: f"{v:.2f}")
for i, (label, _) in enumerate(rows):
    svg.text(xmap(i + 1), top + height + 18, label, anchor="middle")
svg.line(left, ymap(0), left + width, ymap(0), g.INK_SOFT)
for value, text in ((gate["bar"], f"bar {gate['bar']:.3f}"),
                    (side, f"side by side, ZL B {side:+.3f}")):
    svg.add(f'<line x1="{left}" x2="{left + width}" y1="{ymap(value):.1f}" y2="{ymap(value):.1f}" '
            f'stroke="{g.INK_SOFT}" stroke-width="1" stroke-dasharray="5 4"/>')
    svg.text(left + width - 6, ymap(value) - 6, text, anchor="end")
points = {j: {i: (xmap(i + 1) + 14 * (j - .5), ymap(row[key])) for i, (_, row) in enumerate(rows)}
          for j, (_, key, _, _, _) in enumerate(series)}
for j, (_, key, p, color, shape) in enumerate(series):
    for i, (x, y) in points[j].items():
        g.marker(svg, shape, x, y, color, f"{rows[i][0]}: {key} {rows[i][1][key]:+.3f}, p {rows[i][1][p]:.3f}")
x, y = points[0][0]
g.callout(svg, x, y, f"W {score['ZL B']['W']:+.3f}, p = {score['ZL B']['p']:.3f}", 24, -66)
g.better_hint(svg, left, top, width, height, "right", label="more alike")
g.legend(svg, left + width, 90, [(name, color) for name, _, _, color, _ in series])
bottom = g.footnote(svg, ["ZL3b-n, IT2a-n, paragraph text", "t825_above.py · Random(825)"], g.host_specs(),
                    ["A word's column is a glyph count, a proxy for its place on the page."],
                    top + height + 56, "https://github.com/nmoinvaz/voynich-log")
(out / "t825.svg").write_text(svg.finish(bottom))
print("| Reading | W | p | V | pV | words |\n|---|---:|---:|---:|---:|---:|")
for label, r in rows:
    print(f"| {label} | {r['W']:+.3f} | {r['p']:.3f} | {r['V']:+.3f} | {r['pV']:.3f} | {r['words']} |")
print(f"side by side {side:+.3f}, planted column {planted:+.3f}")
