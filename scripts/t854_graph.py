"""T854: r for pairs of e runs at each distance, beside the placebo and the other splits."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t854"
score, placebo = (json.loads((out / f"{n}.json").read_text()) for n in ("score", "placebo"))
series = [("ZL", "ZL", g.SERIES[0], "circle"), ("IT", "IT2a", g.SERIES[1], "square")]
beside = lambda label: lambda k: score["beside"][k][label]
rows = [("2 to 8 words on (rule)", lambda k: score["main"][k]),
        ("next word", beside("lag 1")),
        ("9 to 16 words on", beside("lags 9 to 16")),
        ("17 to 40 words on", beside("lags 17 to 40")),
        ("2 to 8, same paragraph", beside("same paragraph")),
        ("2 to 8, other paragraph", beside("other paragraph")),
        ("2 to 8, Currier A", beside("Currier A")),
        ("2 to 8, Currier B", beside("Currier B")),
        ("placebo: next page", lambda k: placebo[k]),
        ("i runs, 2 to 8", beside("i runs"))]
title = {"supported": "An e run's length carries over to words a few places on",
         "refuted": "An e run's length does not carry over to words a few places on",
         "undecided": "Whether an e run's length carries over is undecided"}
main = score["main"]

svg = g.Svg(760)
svg.text(18, 26, title[score["verdict"]], 17, g.INK, weight="bold")
svg.text(18, 48, "r compares the e run lengths of two words, each against what its own word frame predicts, less the")
svg.text(18, 66, "mean of 999 shuffles of word order within the page. Each gray bar holds about 95% of shuffles.")
left, top, width, height = 220, 108, 496, 500
xmap, ymap = g.axes(svg, left, top, width, height, (-.04, .06), (0, len(rows)),
                    "r, higher is more carried over", "pairs compared",
                    xfmt=lambda v: f"{v:+.2f}" if v else "0", yfmt=lambda v: " " * 26)
y_of = lambda i, j: ymap(len(rows) - .5 - i) + 18 * (j - .5)
for i, (label, pick) in enumerate(rows):
    svg.text(left - 8, ymap(len(rows) - .5 - i) + 4, label, anchor="end")
    for j, (key, name, color, shape) in enumerate(series):
        got, y = pick(key), y_of(i, j)
        half = 1.96 * got["sd"]
        svg.add(f'<rect x="{xmap(-half):.1f}" y="{y - 5:.1f}" width="{xmap(half) - xmap(-half):.1f}" height="10" '
                f'fill="{g.INK_SOFT}" fill-opacity="0.25"/>')
        g.marker(svg, shape, xmap(got["r"]), y, color,
                 f"{name}, {label}: {got['pairs']} pairs, r {got['r']:+.4f}, p {got['p']:.3f}")
x = xmap(.015)
svg.add(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{top}" y2="{top + height}" '
        f'stroke="{g.INK_SOFT}" stroke-width="1" stroke-dasharray="5 4"/>')
svg.text(x + 6, top - 6, "supported from +.015", anchor="start")
g.callout(svg, xmap(main["IT"]["r"]), y_of(0, 1), f"IT2a {main['IT']['r']:+.4f}, floor +.0150", 66, 16)
g.better_arrow(svg, left + width - 100, top + height + 52, left + width - 10, top + height + 52, "more carried")
g.legend(svg, left + width, 86, [(name, color) for _, name, color, _ in series])
bottom = g.footnote(svg, ["ZL3b-n, IT2a-n, paragraph text", "t854_carry.py · Random(854)"],
                    g.host_specs(), [], top + height + 68, "https://github.com/nmoinvaz/voynich-log")
(out / "t854.svg").write_text(svg.finish(bottom))
print("| Pairs | ZL r | ZL p | IT2a r | IT2a p |\n|---|---:|---:|---:|---:|")
for label, pick in rows:
    print(f"| {label} | " + " | ".join(f"{pick(k)['r']:+.4f} | {pick(k)['p']:.3f}" for k, *_ in series) + " |")
