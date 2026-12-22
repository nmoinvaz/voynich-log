"""T700: each hand's value against its threshold, gate passes filled.

Usage: t700_graph.py OUTDIR
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

OUT = Path(sys.argv[1])
HANDS = ("1", "2", "3", "5")
READINGS = (("ZL3b", g.SERIES[0], -.14), ("IT2a", g.SERIES[1], .14))
PANELS = (
    ("next", "Item 9: plume to next word (T619)", "Positive: z at or above 3", "z", (-1, 6), 3),
    ("prime_plume", "Item 9: plume to nearby plumes", "Positive: z at or above 5", "z", (-2, 6), 5),
    ("prime_loop", "Item 9: loop to nearby loops", "Positive: z at or above 5", "z", (-2, 6), 5),
    ("G", "Item 11: G, break ignores next word", "Positive: interval wholly below the dash", "G (chars per char)", (-.8, 1.2), None),
    ("F", "Item 11: F, last word fits the room", "Positive: interval wholly above the dash", "F (chars per char)", (0, 1.0), None),
)


def mark(svg, shape, x, y, color, filled, title):
    fill = color if filled else g.SURFACE
    attr = f'fill="{fill}" stroke="{color}" stroke-width="2"'
    if shape == "circle":
        body = f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" {attr}/>'
    else:
        body = f'<polygon points="{x:.1f},{y - 6:.1f} {x + 6:.1f},{y:.1f} {x:.1f},{y + 6:.1f} {x - 6:.1f},{y:.1f}" {attr}/>'
    svg.add(f"<g>{body}<title>{g.esc(title)}</title></g>")


svg = g.Svg(900)
svg.text(16, 26, "Only the last-word fit can be scored hand by hand", 17, g.INK, weight="bold")
svg.text(16, 46, "Filled: the hand passes the power gate. Hollow: untestable, shown for description only.")
g.legend(svg, 884, 66, [("ZL3b (circle)", g.SERIES[0]), ("IT2a (diamond)", g.SERIES[1])])
for n, (key, title, sub, unit, span, bar) in enumerate(PANELS):
    x0, y0, width, height = 70 + 450 * (n % 2), 126 + 250 * (n // 2), 360, 150
    g.caption(svg, x0 - 50, y0 - 36, title, sub)
    x, y = g.axes(svg, x0, y0, width, height, (.5, 4.5), span, "Davis hand", unit,
                  xfmt=lambda v: HANDS[int(v) - 1] if v == int(v) else "",
                  yfmt=lambda v: f"{v:g}")
    if bar is not None:
        svg.line(x0, y(bar), x0 + width, y(bar), g.INK, 1.5)
    for reading, color, shift in READINGS:
        rows = json.loads((OUT / f"score_{reading}_{key}.json").read_text())
        for i, hand in enumerate(HANDS, 1):
            r = rows[hand]
            px = x(i + shift)
            if bar is None:
                value = r["value"]
                svg.line(px, y(max(span[0], r["lo"])), px, y(min(span[1], r["hi"])), color, 2)
                svg.line(px - 9, y(r["bar"]), px + 9, y(r["bar"]), g.INK, 2)
            else:
                value = r["z"]
            mark(svg, "circle" if reading == "ZL3b" else "diamond", px, y(value), color, r["testable"],
                 f"{reading} hand {hand}: {value:+.3f}, {'testable' if r['testable'] else 'untestable'}")
height = g.footnote(svg, ["ZL3b-n, IT2a-n", "t700_hands.py"], "", [], 126 + 250 * 2 + 190)
(OUT / "t700.svg").write_text(svg.finish(height))
