"""T875: T over its shuffle mean for the true head, the placebo and plants of known size."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t875"
score, scale = (json.loads((out / f"{n}.json").read_text()) for n in ("score", "scale"))
series = [("ZL", "ZL", g.SERIES[0], "circle"), ("IT", "IT2a", g.SERIES[1], "square")]
rows = [("opening gallows (rule)", "head"),
        ("placebo: next paragraph's gallows", "next head"),
        ("shuffled gallows, no change*", "0"),
        ("plant in 25% of body words*", "0.25"),
        ("plant in 50% of body words*", "0.5")]
title = {"supported": "A B paragraph's body spelling goes with the gallows that opens it",
         "explained-by-control": "A head link appears, but the next paragraph's gallows gives it too",
         "refuted": "No sign that a B paragraph's opening gallows changes how its body is spelled",
         "undecided": "Whether a B paragraph's opening gallows goes with its body is undecided"}

svg = g.Svg(760)
svg.text(18, 26, title[score["verdict"]], 17, g.INK, weight="bold")
svg.text(18, 48, "How far apart the bodies under different gallows sit, in glyph shares, within a page.")
svg.text(18, 66, "1 is what the same pages give with the gallows letters shuffled. Plant rows: median and 5 to 95%.")
left, top, width, height = 250, 108, 468, 300
xmap, ymap = g.axes(svg, left, top, width, height, (.5, 6, "log"), (0, len(rows)),
                    "T / mean T over shuffles (log scale), higher is a stronger link", "bodies labeled by",
                    xfmt=lambda v: f"{v:g}", yfmt=lambda v: " " * 33)
y_of = lambda i, j: ymap(len(rows) - .5 - i) + 18 * (j - .5)
x = xmap(1)
svg.add(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{top}" y2="{top + height}" '
        f'stroke="{g.INK_SOFT}" stroke-width="1" stroke-dasharray="5 4"/>')
for i, (label, key) in enumerate(rows):
    svg.text(left - 8, ymap(len(rows) - .5 - i) + 4, label, anchor="end")
    for j, (reading, name, color, shape) in enumerate(series):
        y = y_of(i, j)
        if key in score[reading]:
            got = score[reading][key]
            value, tip = got["ratio"], f"{got['paragraphs']} bodies, ratio {got['ratio']:.2f}, p {got['p']:.2f}"
        else:
            got = scale[reading][key]
            value = got["median"]
            tip = f"median {value:.2f}, found at p <= .01 in {got['found']} of {got['runs']}"
            svg.add(f'<rect x="{xmap(got["5%"]):.1f}" y="{y - 5:.1f}" width="{xmap(got["95%"]) - xmap(got["5%"]):.1f}" '
                    f'height="10" fill="{g.INK_SOFT}" fill-opacity="0.25"/>')
        g.marker(svg, shape, xmap(value), y, color, f"{name}, {label}: {tip}")
ratio = score["ZL"]["head"]["ratio"]
p = [score[k]["head"]["p"] for k, *_ in series]
g.callout(svg, xmap(ratio), y_of(0, 0), f"true gallows: {ratio:.2f}, p {p[0]:.2f} and {p[1]:.2f}", 96, 4)
g.callout(svg, xmap(scale["ZL"]["0.5"]["median"]), y_of(4, 0),
          f"found {scale['ZL']['0.5']['found']} and {scale['IT']['0.5']['found']} of 100", -20, -30)
g.legend(svg, left + width, 86, [(name, color) for _, name, color, _ in series])
bottom = g.footnote(svg, ["*added after the score", "t875_head.py, t875_scale.py · Random(875)"],
                    g.host_specs(), [], top + height + 68, "https://github.com/nmoinvaz/voynich-log")
(out / "t875.svg").write_text(svg.finish(bottom))
print("| Bodies labeled by | ZL | IT2a |\n|---|---:|---:|")
for label, key in rows:
    print(f"| {label} | " + " | ".join(
        f"{score[k][key]['ratio']:.2f}" if key in score[k] else f"{scale[k][key]['median']:.2f}"
        for k, *_ in series) + " |")
