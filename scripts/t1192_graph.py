"""T813's B margin (X minus bar) per variant and reading, logged and replayed. Writes results/t1192/margins.svg.
Usage: t1192_graph.py (from the repo root)"""
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import data_graphs as G  # noqa: E402

VARIANTS = dict(V0="original", V1="second branches", V2="? barriers", V3="all barriers", V4="second + ? barriers")
rows = []
for reading in ("ZL3b", "IT2a"):
    for v, label in VARIANTS.items():
        margins = []
        for base in ("results/t813", "results/t1192/replay"):
            s = json.loads((Path(base) / v / "score.json").read_text())["cells"][reading]["B"]
            margins.append(s["X"] - s["bar"])
        rows.append((f"{reading} {v}, {label}", *margins))
same = sum(a == b for _, a, b in rows)
W, X, PW, TOP, ROW = 760, 214, 456, 92, 28
PH = ROW * len(rows)

svg = G.Svg(W)
svg.text(16, 24, f"T1192: the replay of T813 gives the same language B margin in {same} of {len(rows)} rows", size=15,
         fill=G.INK, weight="bold")
svg.text(16, 42, "Repeated three-word windows X minus the bar from 20 shuffles. Below zero, B does not clear its bar.",
         size=11)
G.legend(svg, W - 16, 66, [("logged by T813 (circle)", G.SERIES[0]), ("replay (diamond)", G.SERIES[1])])
xm, ym = G.axes(svg, X, TOP, PW, PH, (-10, 15), (0, len(rows)), "margin over the bar (windows)", "reading and variant",
                xfmt=lambda v: f"{v:+g}" if v else "0", yfmt=lambda v: " " * 24)
svg.line(xm(0), TOP, xm(0), TOP + PH, G.INK_SOFT, 1.5)
for i, (name, old, new) in enumerate(rows):
    y = TOP + ROW * (i + .5)
    svg.text(X - 8, y + 4, name, size=11, anchor="end")
    G.marker(svg, "circle", xm(old), y - 5, G.SERIES[0], f"{name}, logged: {old:+.2f}")
    G.marker(svg, "diamond", xm(new), y + 5, G.SERIES[1], f"{name}, replay: {new:+.2f}")
    svg.text(xm(max(old, new)) + 12, y + 4, f"{new:+.2f}", size=11, tabular=True)
    print(f"{name}\t{old:+.2f}\t{new:+.2f}")
G.callout(svg, xm(rows[1][2]), TOP + ROW * 1.5 + 5, "the only miss", dx=64, dy=14)
G.better_hint(svg, X, TOP, PW, PH, "axis", label="clears")
h = G.footnote(svg, ["t813_variants.py and t790_phrase.py unchanged, python 3.14.10, seed 790"],
               G.host_specs(), [], TOP + PH + 48, "https://github.com/nmoinvaz/voynich-log")
Path("results/t1192/margins.svg").write_text(svg.finish(h))
