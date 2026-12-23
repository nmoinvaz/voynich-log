"""T835: what the gate and the placebo gave, against the rule's +5% bar."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t1194/replay"
gate, placebo = (json.loads((out / f"{n}.json").read_text()) for n in ("gate", "placebo"))
series = [("ZL", "ZL", g.SERIES[0], "circle"), ("IT", "IT2a", g.SERIES[1], "square")]
rows = [("6% clumps planted (20)", "clumps"), ("nothing planted (200)", "nothing"),
        ("length lean only (20)", "length"), ("placebo: next page", None)]

svg = g.Svg(760)
svg.text(18, 26, "T835 stopped at its gate: one unplanted copy in 200 passed, and none was allowed",
         17, g.INK, weight="bold")
svg.text(18, 48, "R is the once-only pairs on a line over their shuffle mean. Marks are means, bars run from the "
                 "lowest run to the highest.")
svg.text(18, 66, "Gate rows are shuffled copies. The placebo is the text as written, paired across pages. "
                 "No real same-line count was made.")
left, top, width, height = 216, 108, 500, 280
xmap, ymap = g.axes(svg, left, top, width, height, (-.08, .16), (0, len(rows)),
                    "R (%), higher is more clumped", "gate arm (runs per reading)",
                    xfmt=lambda v: f"{100 * v:+.0f}%" if v else "0", yfmt=lambda v: " " * 26)
y_of = lambda i, j: ymap(len(rows) - .5 - i) + 24 * (j - .5)
for i, (label, arm) in enumerate(rows):
    svg.text(left - 8, ymap(len(rows) - .5 - i) + 4, label, anchor="end")
    for j, (key, name, color, shape) in enumerate(series):
        y = y_of(i, j)
        if arm:
            got = gate[key]["arms"][arm]
            value, (low, high) = got["R"], got["R range"]
            svg.line(xmap(low), y, xmap(high), y, color, 2)
            tip = f"{name}: mean R {value:+.1%}, {got['supported']} of {got['runs']} supported"
        else:
            value, tip = placebo[key]["R"], f"{name}: R {placebo[key]['R']:+.1%}, p {placebo[key]['p']:.3f}"
        g.marker(svg, shape, xmap(value), y, color, tip)
bar = xmap(.05)
svg.add(f'<line x1="{bar:.1f}" x2="{bar:.1f}" y1="{top}" y2="{top + height}" '
        f'stroke="{g.INK_SOFT}" stroke-width="1" stroke-dasharray="5 4"/>')
svg.text(bar + 6, top + 14, "rule's bar +5%")
g.callout(svg, xmap(gate["ZL"]["arms"]["nothing"]["R range"][1]), y_of(1, 0), "this copy failed the gate", 44, -20)
g.better_arrow(svg, left + width - 90, top + height + 52, left + width - 10, top + height + 52, "more clumped")
g.legend(svg, left + width, 92, [(name, color) for _, name, color, _ in series])
bottom = g.footnote(svg, ["ZL3b-n, IT2a-n, Currier B paragraph text", "t835_clumps.py · Random(835)"],
                    g.host_specs(), ["The gate failed as filed; the score was not run."], top + height + 68,
                    "https://github.com/nmoinvaz/voynich-log")
(out / "t835.svg").write_text(svg.finish(bottom))
print("| Arm | ZL mean R | ZL range | IT2a mean R | IT2a range |\n|---|---:|---|---:|---|")
for label, arm in rows:
    cells = []
    for key, *_ in series:
        if arm:
            got = gate[key]["arms"][arm]
            cells += [f"{got['R']:+.1%}", f"{got['R range'][0]:+.1%} to {got['R range'][1]:+.1%}"]
        else:
            cells += [f"{placebo[key]['R']:+.1%}", f"p {placebo[key]['p']:.3f}"]
    print(f"| {label} | " + " | ".join(cells) + " |")
