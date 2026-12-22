"""T867: D for line-end runs, beside the placebo and the other splits."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t867"
score, bframes = (json.loads((out / f"{n}.json").read_text()) for n in ("score", "bframes"))
series = [("ZL", "ZL", g.SERIES[0], "circle"), ("IT", "IT2a", g.SERIES[1], "square")]
beside = lambda label: lambda k: score["beside"][k][label]
rows = [("last word of line (rule)", lambda k: score["main"][k]["line end"]),
        ("placebo: middle word", lambda k: score["main"][k]["placebo"]),
        ("frame means from B only*", lambda k: bframes[k]["line end"]),
        ("e runs alone", beside("e runs")),
        ("i runs alone", beside("i runs")),
        ("Currier A lines", beside("Currier A")),
        ("last word of a paragraph", beside("paragraph-final lines"))]
title = {"supported": "B writes shorter e and i runs in the last word of a line",
         "refuted": "B does not write shorter e and i runs in the last word of a line",
         "undecided": "Whether B shortens e and i runs at line end is undecided"}

svg = g.Svg(760)
svg.text(18, 26, title[score["verdict"]], 17, g.INK, weight="bold")
svg.text(18, 48, "D is the change in the share of runs that are two or more glyphs long, against the same word frame")
svg.text(18, 66, "mid-line, on the same page. Each gray bar is D ± 1.645 standard errors (delete one page).")
left, top, width, height = 220, 108, 496, 364
xmap, ymap = g.axes(svg, left, top, width, height, (-.20, .05), (0, len(rows)),
                    "D (percentage points), lower is shorter at line end", "word tested",
                    xfmt=lambda v: f"{v * 100:+.0f}" if v else "0", yfmt=lambda v: " " * 26)
y_of = lambda i, j: ymap(len(rows) - .5 - i) + 18 * (j - .5)
x = xmap(0)
svg.add(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{top}" y2="{top + height}" '
        f'stroke="{g.INK_SOFT}" stroke-width="1" stroke-dasharray="5 4"/>')
for i, (label, pick) in enumerate(rows):
    svg.text(left - 8, ymap(len(rows) - .5 - i) + 4, label, anchor="end")
    for j, (key, name, color, shape) in enumerate(series):
        got, y = pick(key), y_of(i, j)
        half = 1.645 * got["SE"]
        svg.add(f'<rect x="{xmap(got["D"] - half):.1f}" y="{y - 5:.1f}" width="{xmap(half) - xmap(-half):.1f}" height="10" '
                f'fill="{g.INK_SOFT}" fill-opacity="0.25"/>')
        g.marker(svg, shape, xmap(got["D"]), y, color,
                 f"{name}, {label}: {got['runs']} runs, D {got['D'] * 100:+.1f} points, p {got['p']:.4f}")
rule = score["main"]["ZL"]["line end"]
g.callout(svg, xmap(rule["D"]), y_of(0, 0), f"ZL {rule['D'] * 100:+.1f} points, p {rule['p']:.4f}", -125, -4)
g.better_arrow(svg, left + 90, top + height + 52, left + 10, top + height + 52, "shorter")
g.legend(svg, left + width, 86, [(name, color) for _, name, color, _ in series])
bottom = g.footnote(svg, ["*added after the score", "t867_squeeze.py · Random(867)"],
                    g.host_specs(), [], top + height + 68, "https://github.com/nmoinvaz/voynich-log")
(out / "t867.svg").write_text(svg.finish(bottom))
print("| Word tested | ZL D | ZL p | IT2a D | IT2a p |\n|---|---:|---:|---:|---:|")
for label, pick in rows:
    print(f"| {label} | " + " | ".join(f"{pick(k)['D']:+.3f} | {pick(k)['p']:.4f}" for k, *_ in series) + " |")
