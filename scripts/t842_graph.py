"""T842: once-only pairs over their shuffle mean, on a line and at other distances."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t842"
score, placebo = (json.loads((out / f"{n}.json").read_text()) for n in ("score", "placebo"))
series = [("ZL", "ZL", g.SERIES[0], "circle"), ("IT", "IT2a", g.SERIES[1], "square")]
rows = [("same line, 2+ apart (rule)", lambda k: score["main"][k]),
        ("touching words", lambda k: score["beside"][k]["adjacent"]),
        ("next line", lambda k: score["beside"][k]["next line"]),
        ("4 or more lines apart", lambda k: score["beside"][k]["4 or more lines apart"]),
        ("placebo: next page", lambda k: placebo[k]),
        ("Currier A, same line", lambda k: score["beside"][k]["Currier A"])]
title = {"supported": "B's once-only words come in clumps on a line",
         "refuted": "B's once-only words do not clump on a line by the rule's measure",
         "undecided": "Whether B's once-only words clump on a line is undecided"}
main = score["main"]

svg = g.Svg(760)
svg.text(18, 26, title[score["verdict"]], 17, g.INK, weight="bold")
svg.text(18, 48, "R is the pairs of once-only words over their mean in 999 shuffles. Shuffles hold the page, its third,")
svg.text(18, 66, "the paragraph line, the line slot and the word length. Each gray bar holds 95% of them.")
left, top, width, height = 236, 108, 480, 360
xmap, ymap = g.axes(svg, left, top, width, height, (-.1, .14), (0, len(rows)),
                    "R (%), higher is more clumped", "pairs counted",
                    xfmt=lambda v: f"{100 * v:+.0f}%" if v else "0", yfmt=lambda v: " " * 26)
y_of = lambda i, j: ymap(len(rows) - .5 - i) + 22 * (j - .5)
for i, (label, pick) in enumerate(rows):
    svg.text(left - 8, ymap(len(rows) - .5 - i) + 4, label, anchor="end")
    for j, (key, name, color, shape) in enumerate(series):
        got, y = pick(key), y_of(i, j)
        half = 1.96 * got["SD"] / got["E"]
        svg.add(f'<rect x="{xmap(-half):.1f}" y="{y - 5:.1f}" width="{xmap(half) - xmap(-half):.1f}" height="10" '
                f'fill="{g.INK_SOFT}" fill-opacity="0.25"/>')
        g.marker(svg, shape, xmap(got["R"]), y, color,
                 f"{name}, {label}: {got['X']} pairs against {got['E']:.1f}, R {got['R']:+.1%}, p {got['p']:.3f}")
for value, label, side in ((.03, "refuted below +3%", "end"), (.05, "supported from +5%", "start")):
    x = xmap(value)
    svg.add(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{top}" y2="{top + height}" '
            f'stroke="{g.INK_SOFT}" stroke-width="1" stroke-dasharray="5 4"/>')
    svg.text(x + (6 if side == "start" else -6), top - 6, label, anchor=side)
g.callout(svg, xmap(main["ZL"]["R"]), y_of(0, 0), f"ZL {main['ZL']['R']:+.1%}, p {main['ZL']['p']:.3f}", 110, -4)
g.better_arrow(svg, left + width - 90, top + height + 52, left + width - 10, top + height + 52, "more clumped")
g.legend(svg, left + width, 86, [(name, color) for _, name, color, _ in series])
bottom = g.footnote(svg, ["ZL3b-n, IT2a-n, Currier B paragraph text", "t842_clumps.py · Random(842)"],
                    g.host_specs(), [], top + height + 68, "https://github.com/nmoinvaz/voynich-log")
(out / "t842.svg").write_text(svg.finish(bottom))
print("| Pairs | ZL R | ZL p | IT2a R | IT2a p |\n|---|---:|---:|---:|---:|")
for label, pick in rows:
    print(f"| {label} | " + " | ".join(f"{pick(k)['R']:+.1%} | {pick(k)['p']:.3f}" for k, *_ in series) + " |")
