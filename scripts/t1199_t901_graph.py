"""T901: the touching-word order left over once two glyphs at each edge give the expected share."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

results = Path(__file__).resolve().parents[1] / "results"
gate, score = (json.loads((results / "t1199/replay" / f"{n}.json").read_text()) for n in ("gate", "score"))
before = json.loads((results / "t881/gate.json").read_text())
readings = [("ZL", "ZL", g.SERIES[0], "circle"), ("IT", "IT2a", g.SERIES[1], "square")]


def excess(r):
    return r["S"] - r["S_null"]


def manuscript(part, key="edges"):
    def get(name):
        r = score["readings"][name][part][key]["all"]
        return excess(r), r["p"]
    return get


def plant(arm, key="edges"):
    return lambda name: (gate[name][arm][key]["S_minus_null"], None)


rows = [("manuscript (rule)", manuscript("adjacent")),
        ("manuscript, one glyph (T881)", manuscript("adjacent", "one_glyph")),
        ("placebo: word from half a page away", manuscript("placebo")),
        ("shuffled manuscript, no order", plant("shuffled")),
        ("shuffled, word order 70/30", plant("word")),
        ("shuffled, common-word order 75/25", plant("common")),
        ("shuffled, edge-only order", plant("edge")),
        ("edge-only order, one glyph (T881)", plant("edge", "one_glyph"))]
title = {"supported": "Touching words keep an order that two glyphs at each edge do not give",
         "explained-by-control": "An order shows past the edges, but words half a page apart give it too",
         "refuted": "Two glyphs at each edge give the order of touching words",
         "undecided": "Past two glyphs at each edge, a word order clears the bar in ZL3b only"}

values = {(i, name): get(name) for i, (_, get) in enumerate(rows) for name, *_ in readings}
low = min(-.02, min(v for v, _ in values.values()) - .005)
high = max(.07, max(v for v, _ in values.values()) + .01)

svg = g.Svg(760)
svg.text(18, 26, title[score["verdict"]], 17, g.INK, weight="bold")
svg.text(18, 48, "S minus its mean over exchanged copies, for pairs touching twice or more. Plants are means of 40 sets.")
svg.text(18, 66, "0 is what the edges give. The rule reads two glyphs on each side of the gap, T881 read one.")
left, top, width, height = 260, 108, 458, 380
xmap, ymap = g.axes(svg, left, top, width, height, (low, high), (0, len(rows)),
                    "S minus exchanged mean, higher is a stronger preference", "text scored",
                    xfmt=lambda v: f"{v:g}", yfmt=lambda v: " " * 33)
y_of = lambda i, j: ymap(len(rows) - .5 - i) + 16 * (j - .5)
for at, dash in ((0, ""), (.02, "5 4")):
    x = xmap(at)
    svg.add(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{top}" y2="{top + height}" '
            f'stroke="{g.INK_SOFT}" stroke-width="1" stroke-dasharray="{dash}"/>')
svg.text(xmap(.02) + 6, top + height - 8, "refute bar .02")
for i, (label, _) in enumerate(rows):
    svg.text(left - 8, ymap(len(rows) - .5 - i) + 4, label, anchor="end")
    for j, (name, shown, color, shape) in enumerate(readings):
        value, p = values[i, name]
        tip = f"{shown}, {label}: {value:+.3f}" + (f", p {p:.3f}" if p is not None else ", mean of 40 sets")
        g.marker(svg, shape, xmap(value), y_of(i, j), color, tip)
real = [values[0, name] for name, *_ in readings]
g.callout(svg, xmap(real[1][0]), y_of(0, 1),
          f"p {real[0][1]:.3f} and {real[1][1]:.3f}, bar .01", 130, 2)
g.legend(svg, left + width, 86, [(shown, color) for _, shown, color, _ in readings])
bottom = g.footnote(svg, ["t901_edges.py · 999 draws · ZL3b and IT2a"],
                    g.host_specs(), [], top + height + 68, "https://github.com/nmoinvaz/voynich-log")
(results / "t1199/replay/t901.svg").write_text(svg.finish(bottom))

print("| Text scored | ZL | IT2a |\n|---|---:|---:|")
for i, (label, _) in enumerate(rows):
    print(f"| {label} | " + " | ".join(f"{values[i, name][0]:+.3f}" for name, *_ in readings) + " |")


def kept(edges, one_glyph):
    return f"{edges / one_glyph:.0%}"


print("\n| Share of the one-glyph excess that stays | ZL | IT2a |\n|---|---:|---:|")
for label, pick in (("manuscript", lambda name: score["readings"][name]["adjacent"]),
                    ("Latin in the layout", lambda name: score["readings"][name]["Latin"]["adjacent"]),
                    ("Naibbe in the layout", lambda name: score["readings"][name]["Naibbe"]["adjacent"])):
    print(f"| {label} | " + " | ".join(
        kept(excess(pick(name)["edges"]["all"]), excess(pick(name)["one_glyph"]["all"]))
        for name, *_ in readings) + " |")
print("| word order 70/30, T881's plant | " + " | ".join(
    kept(gate[name]["word"]["edges"]["S_minus_null"], before[name]["planted_70_30"]["adj"]["S_minus_null"])
    for name, *_ in readings) + " |")
print("| edge-only order | " + " | ".join(
    kept(gate[name]["edge"]["edges"]["S_minus_null"], gate[name]["edge"]["one_glyph"]["S_minus_null"])
    for name, *_ in readings) + " |")
