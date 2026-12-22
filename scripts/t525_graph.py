"""Near-repeat and edge excess against h: T521's habit and T525's two readings. Usage: t525_graph.py RESULTS_DIR (results/t525)"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402

out = Path(sys.argv[1]); R = json.load(open(out / "t525.json")); Q = json.load(open(out.parent / "t521/t521.json"))
V = R["voynich"]["B"]


def series(runs, prefix, hs):
    return [(h, [x for j, x in runs.items() if j.split("|")[:-1] == [*prefix, "B", str(h)]]) for h in hs]


SERIES = [("T521: across all tables", dg.SERIES[0], "circle", series(Q["fit"], [], (0, .1, .25, .5, .75, 1.0))),
          ("inside the chart's table (the issue's rule)", dg.SERIES[1], "square", series(R["fit"], ["table"], (0, .1, .25, .5, 1.0))),
          ("in the card's place (second reading)", dg.SERIES[2], "diamond", series(R["fit"], ["card"], (0, .1, .25, .5, 1.0)))]
assert all(r for *_, pts in SERIES for _, r in pts)


def panel(x, get, title, ylab, lim, yfmt, target, tip):
    svg.text(x, 111, title, size=11, fill=dg.INK)
    X, Y = dg.axes(svg, x, 125, 340, 240, (-.05, 1.05), lim, "h, chance of taking the nearest spelling", ylab,
                   xfmt=lambda v: f"{v:g}", yfmt=yfmt)
    svg.line(x, Y(target), x + 340, Y(target), dg.WARN, 1.5)
    svg.text(x + 336, Y(target) - 5, f"Voynich B {tip.format(target)}", size=10, anchor="end")
    for name, col, shape, pts in SERIES:
        line = [(h, statistics.median(map(get, r))) for h, r in pts]
        for (a, u), (b, v) in zip(line, line[1:]): svg.line(X(a), Y(u), X(b), Y(v), col, 2)
        for h, v in line: dg.marker(svg, shape, X(h), Y(v), col, f"{name}, h {h}: {tip.format(v)}")
    return X, Y


def at(i, h, get): return statistics.median(map(get, dict(SERIES[i][3])[h]))


near, edge = (lambda x: x["near"]), (lambda x: x["gates"]["edge"])
svg = dg.Svg(900)
dg.caption(svg, 60, 24, "A table holds one spelling per letter, so a habit kept inside it changes nothing",
           "Cipher B, medians of fit seeds 480-482, against the chance h that the scribe's habit takes him.")
for k, (name, col, *_) in enumerate(SERIES): dg.legend(svg, 880, 24 + 16 * k + 36, [(name, col)])
X, Y = panel(70, near, "Near-repeat excess", "near-repeat excess (share of shuffled)", (-.3, 2.0), lambda v: f"{v:+.0%}", V["near"], "{:+.1%}")
svg.line(70, Y(0), 410, Y(0), dg.GRID, 1)
dg.callout(svg, X(1.0), Y(at(1, 1.0, near)), f"no change: {at(1, 1.0, near):+.1%}", dx=-70, dy=-26)
X, Y = panel(510, edge, "Edge MI excess (junction coupling)", "edge MI excess (bits)", (0, .3), lambda v: f"{v:.2f}", V["gates"]["edge"], "{:+.3f}")
dg.callout(svg, X(.25), Y(at(0, .25, edge)), f"T521 h .25: {at(0, .25, edge):+.3f}", dx=30, dy=20)
print("series h near edge")
for name, _, _, pts in SERIES:
    for h, r in pts: print(name, h, f"{statistics.median(map(near, r)):+.1%} {statistics.median(map(edge, r)):+.3f}")
height = dg.footnote(svg, ["scripts/t525_table_nearest.py and t521_nearest_spelling.py", "Greshko Naibbe tables", "Latin Bible, first 56,000 letters"],
                     dg.host_specs(), ["not a blind design: set up after T509 and T521"], 420, "github.com/nmoinvaz/voynich-log")
(out / "t525.svg").write_text(svg.finish(height))
