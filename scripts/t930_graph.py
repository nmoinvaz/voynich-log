"""T930: how far each shape split sits above its shuffles, with the .01 line of each test."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

results = Path(__file__).resolve().parents[1] / "results/t930"
score = json.loads((results / "score.json").read_text())
rule, contrasts = score["questions"], score["eva_contrasts"]

rows = [("sh shapes (rule, Q1)", rule["sh"]), ("rare o, y, r shapes (rule, Q2)", rule["rare"]),
        ("o alone: A against o", rule["rare"]["families"]["o"]),
        ("y alone: ( against 9", rule["rare"]["families"]["y"]),
        ("r alone: x Y against y", rule["rare"]["families"]["r"]),
        ("sh, two glyphs of context", rule["sh"]["two_glyph_context"]),
        ("rare, two glyphs of context", rule["rare"]["two_glyph_context"]),
        ("EVA k and t as one sign", contrasts["k/t"]), ("EVA ch and sh as one sign", contrasts["ch/sh"])]


def scaled(r, key):
    return (r[key] - r["null_mean"]) / r["null_sd"]


values = [scaled(r, "S") for _, r in rows]
bars = [scaled(r, "null_99") for _, r in rows]
low, high = min(-4, *values) - .5, max(*values, *bars) + 1
called = [rule[q]["verdict"] for q in ("sh", "rare")]
title = {("refuted", "refuted"): "v101's sh and rare shapes do not stay with the word",
         ("supported", "refuted"): "A word keeps its sh shape; the rare shapes do not stay with it",
         ("refuted", "supported"): "A word keeps its rare shapes; the sh shape does not stay with it",
         ("supported", "supported"): "A word keeps both its sh shape and its rare shapes"}.get(
             tuple(called), f"sh: {called[0]}. Rare o, y and r shapes: {called[1]}.")

svg = g.Svg(760)
svg.text(18, 26, title, 17, g.INK, weight="bold")
svg.text(18, 48, "Does a word type that leans to a shape in one half of the quires lean to it in the other?")
svg.text(18, 66, "0 is what shuffled shapes give. A test is called when its dot passes its own .01 tick.")
left, top, width, height = 230, 100, 488, 380
xmap, ymap = g.axes(svg, left, top, width, height, (low, high), (0, len(rows)),
                    "S above its shuffle mean, in shuffle SDs, higher is more word-bound", "shapes tested",
                    xfmt=lambda v: f"{v:g}", yfmt=lambda v: " " * 30)
x0 = xmap(0)
svg.add(f'<line x1="{x0:.1f}" x2="{x0:.1f}" y1="{top}" y2="{top + height}" stroke="{g.INK_SOFT}" stroke-width="1"/>')
for i, ((label, r), value, bar) in enumerate(zip(rows, values, bars)):
    y = ymap(len(rows) - .5 - i)
    svg.text(left - 8, y + 4, label, anchor="end")
    svg.add(f'<line x1="{xmap(bar):.1f}" x2="{xmap(bar):.1f}" y1="{y - 9:.1f}" y2="{y + 9:.1f}" '
            f'stroke="{g.INK}" stroke-width="2"/>')
    g.marker(svg, "circle", xmap(value), y, g.SERIES[0 if i < 2 else 1],
             f"{label}: {value:+.1f} SD, p {r['p']:.4f}")
for i in (0, 1):
    y = ymap(len(rows) - .5 - i)
    g.callout(svg, xmap(values[i]), y, f"p {rows[i][1]['p']:.2f}", -30, 0)
g.legend(svg, left + width, 86, [("the filed rule", g.SERIES[0]), ("beside, no verdict", g.SERIES[1])])
bottom = g.footnote(svg, ["t930_forms.py · GC2a · 10,000 shuffles"],
                    g.host_specs(), [], top + height + 68, "https://github.com/nmoinvaz/voynich-log")
(results / "t930.svg").write_text(svg.finish(bottom))

print("| Shapes tested | S | S in shuffle SDs | p |\n|---|---:|---:|---:|")
for (label, r), value in zip(rows, values):
    print(f"| {label} | {r['S']:.1f} | {value:+.1f} | {r['p']:.4f} |")
