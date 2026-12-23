"""Label contrast per reading and group, matched on bands alone and on bands plus first and last
glyph, from T623's table and the replay's. Writes results/t1161/contrast.svg.
Usage: t1161_graph.py (from the repo root)"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import data_graphs as G  # noqa: E402

D = Path("results/t1161")


def table(path):
    rows = [[x.strip() for x in line.strip("|").split("|")] for line in path.read_text().splitlines()]
    return {(c[0], c[1]): (float(c[4]), float(c[7]), float(c[8])) for c in rows if c[0] in ("ZL", "IT2a") and len(c) == 10}


old, new = table(Path("results/t623/t623.md")), table(D / "replay/t623.md")
assert len(new) == 10 and old.keys() == new.keys()
same = sum(old[k] == new[k] for k in new)
W, X, PW, TOP, ROW = 760, 214, 454, 92, 26
PH = ROW * len(new)

svg = G.Svg(W)
svg.text(16, 24, f"T1161: the replay of T623 gives the same contrast in {same} of {len(new)} rows", size=15, fill=G.INK, weight="bold")
svg.text(16, 42, "Label recurrence, recipes minus herbal B, against matched non-labels. Below zero leans to herbal B.", size=11)
G.legend(svg, W - 16, 62, [("matched on bands", G.SERIES[0]), ("bands and first + last glyph", G.SERIES[1])])
xm, ym = G.axes(svg, X, TOP, PW, PH, (-25, 5), (0, len(new)), "contrast (percentage points)", "reading and label group",
                xfmt=lambda v: f"{v:g}", yfmt=lambda v: " " * 28)  # blank ticks push the y title clear of the row names
svg.line(xm(0), TOP, xm(0), TOP + PH, G.INK_SOFT)
for i, ((reading, group), (bands, both, change)) in enumerate(new.items()):
    name = f"{reading} {group}"
    assert abs(both - bands - change) < .015
    y = TOP + ROW * (i + .5)
    svg.text(X - 8, y + 4, name, size=11, anchor="end")
    svg.line(xm(bands), y, xm(both), y, G.INK_SOFT)
    G.marker(svg, "circle", xm(bands), y, G.SERIES[0], f"{name}, bands: {bands:+.2f}")
    G.marker(svg, "diamond", xm(both), y, G.SERIES[1], f"{name}, bands and ends: {both:+.2f}")
    svg.text(xm(max(bands, both)) + 10, y + 4, f"{change:+.2f}", size=11, tabular=True)
    print(f"{name}\t{bands:+.2f}\t{both:+.2f}\t{change:+.2f}")
G.better_hint(svg, X, TOP, PW, PH, "axis", label="herbal", reverse=True)
G.callout(svg, xm(new["IT2a", "Pharmacy"][1]), ym(len(new) - 5.5), "IT2a pharmacy, p .0504", dx=128, dy=-40)
h = G.footnote(svg, ["scripts/t623_labels.py, unchanged, python 3.14.10", "values: results/t1161/replay/t623.md",
                     "number right of each row: change from adding the two glyphs"], G.host_specs(), [], TOP + PH + 48,
               "https://github.com/nmoinvaz/voynich-log")
(D / "contrast.svg").write_text(svg.finish(h))
