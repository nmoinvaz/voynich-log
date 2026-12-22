"""T881: how far the order of touching words sits from its exchanged copies, beside controls."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t881"
fixture, gate, score, after = (json.loads((out / f"{n}.json").read_text())
                               for n in ("fixture", "gate", "score", "after"))
readings = [("ZL", "ZL", g.SERIES[0], "circle"), ("IT", "IT2a", g.SERIES[1], "square")]


def excess(r):
    return r["S"] - r["S_null"]


def manuscript(key, part):
    return lambda name: (excess(score["readings"][name][key][part]), score["readings"][name][key][part]["p"])


def control(text):
    return lambda name: (excess(fixture[name][text]["adj"]), fixture[name][text]["adj"]["p"])


def plant(arm):
    return lambda name: (gate[name][arm]["adj"]["S_minus_null"], None)


def strict(name):
    r = score["readings"][name]["two_glyph_frames"]
    return excess(r), r["p"]


rows = [("manuscript (rule)", manuscript("adjacent", "all")),
        ("manuscript, two-glyph exchange*", strict),
        ("plant 70/30, two-glyph exchange*", lambda name: (after[name]["planted_70_30"]["S_minus_null"], None)),
        ("placebo: word from half a page away", manuscript("placebo", "all")),
        ("shuffled manuscript, no order", plant("shuffled")),
        ("shuffled, order planted 70/30", plant("planted_70_30")),
        ("shuffled, order planted 75/25", plant("planted")),
        ("Latin in the page layout", control("Latin")),
        ("Naibbe ciphertext in the layout", control("Naibbe"))]
title = {"supported": "Touching words keep a preferred order beyond their first and last glyph",
         "explained-by-control": "An order preference shows, but words half a page apart give it too",
         "refuted": "No sign that touching words have a preferred order",
         "undecided": "Whether touching words have a preferred order is undecided"}

values = {(i, name): get(name) for i, (_, get) in enumerate(rows) for name, *_ in readings}
low = min(-.05, min(v for v, _ in values.values()) - .02)
high = max(v for v, _ in values.values()) + .06

svg = g.Svg(760)
svg.text(18, 26, title[score["verdict"]], 17, g.INK, weight="bold")
svg.text(18, 48, "S minus its mean over exchanged copies, for word pairs that touch at least twice.")
svg.text(18, 66, "0 is no preference. Words are exchanged only within a page and between equal edge glyphs.")
left, top, width, height = 260, 108, 458, 400
xmap, ymap = g.axes(svg, left, top, width, height, (low, high), (0, len(rows)),
                    "S minus exchanged mean, higher is a stronger preference", "text scored",
                    xfmt=lambda v: f"{v:g}", yfmt=lambda v: " " * 33)
y_of = lambda i, j: ymap(len(rows) - .5 - i) + 16 * (j - .5)
for at, dash in ((0, ""), (.04, "5 4")):
    x = xmap(at)
    svg.add(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{top}" y2="{top + height}" '
            f'stroke="{g.INK_SOFT}" stroke-width="1" stroke-dasharray="{dash}"/>')
svg.text(xmap(.04) + 6, top + height - 8, "refute bar .04")
for i, (label, _) in enumerate(rows):
    svg.text(left - 8, ymap(len(rows) - .5 - i) + 4, label, anchor="end")
    for j, (name, shown, color, shape) in enumerate(readings):
        value, p = values[i, name]
        tip = f"{shown}, {label}: {value:+.3f}" + (f", p {p:.3f}" if p is not None else ", mean of the sets")
        g.marker(svg, shape, xmap(value), y_of(i, j), color, tip)
real = [values[0, name] for name, *_ in readings]
g.callout(svg, xmap(real[0][0]), y_of(0, 0),
          f"{real[0][0]:+.3f} and {real[1][0]:+.3f}, p {real[0][1]:.3f} and {real[1][1]:.3f}", 110, 2)
g.legend(svg, left + width, 86, [(shown, color) for _, shown, color, _ in readings])
bottom = g.footnote(svg, ["*side number; the plant and its exchange were added after the score",
                       "t881_order.py · Random(881) · 999 draws · ZL3b and IT2a"], g.host_specs(), [], top + height + 68,
                    "https://github.com/nmoinvaz/voynich-log")
(out / "t881.svg").write_text(svg.finish(bottom))
print("| Text scored | ZL | IT2a |\n|---|---:|---:|")
for i, (label, _) in enumerate(rows):
    print(f"| {label} | " + " | ".join(f"{values[i, name][0]:+.3f}" for name, *_ in readings) + " |")
