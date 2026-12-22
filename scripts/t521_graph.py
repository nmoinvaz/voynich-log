"""Graph of T521's near-repeat excess and reader accuracy against h. Usage: t521_graph.py RESULTS_DIR (results/t521)"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402

out = Path(sys.argv[1]); R = json.load(open(out / "t521.json"))
V, best = R["voynich"], R["chosen"]
hs = [0, .1, .25, .5, .75, 1.0]
B_COL, A_COL = dg.SERIES[0], dg.SERIES[1]


def cells(tag, L, h, k):
    return [x[k] for j, x in R[tag].items() if j.split("|")[0] == L and float(j.split("|")[1]) == h]


def panel(x, k, title, ylab, lim, yfmt, tip):
    svg.text(x, 91, title, size=11, fill=dg.INK)
    X, Y = dg.axes(svg, x, 105, 340, 240, (-.05, 1.08), lim, "h, chance of taking the nearest spelling", ylab,
                   xfmt=lambda v: f"{v:g}", yfmt=yfmt)
    pts = [(h, statistics.median(cells("fit", "B", h, k))) for h in hs]
    for (a, u), (b, v) in zip(pts, pts[1:]): svg.line(X(a), Y(u), X(b), Y(v), B_COL, 2)
    for h, v in pts: dg.marker(svg, "circle", X(h), Y(v), B_COL, f"B, fit seeds 480-482, h {h}: {tip.format(v)}")
    for L, col, shift in (("B", B_COL, .025), ("A", A_COL, .045)):
        v = statistics.median(cells("verdict_runs", L, best, k))
        dg.marker(svg, "diamond", X(best + shift), Y(v), col, f"{L}, seeds 530-534, h {best}: {tip.format(v)}")
    return X, Y


svg = dg.Svg(900)
dg.caption(svg, 60, 24, f"A scribe who picks the spelling nearest his last words: {R['verdict']}",
           "Circles: B medians, fit seeds 480-482. Diamonds: verdict seeds 530-534 at the chosen h.")
dg.legend(svg, 880, 62, [("cipher B", B_COL), ("cipher A, held out", A_COL)])
X, Y = panel(70, "near", "Near-repeat excess (lines: Voynich)", "near-repeat excess (share of shuffled)", (-.25, 1.6),
             lambda v: f"{v:+.0%}", "{:+.1%}")
for L, col in (("B", B_COL), ("A", A_COL)):
    t = V[L]["near"]; svg.line(70, Y(t), 410, Y(t), col, 1.5); svg.text(406, Y(t) + (-5 if L == "B" else 13), f"Voynich {L} {t:+.1%}", size=10, anchor="end")
svg.line(70, Y(0), 410, Y(0), dg.WARN, 1); svg.text(406, Y(0) - 4, "zero", size=10, anchor="end")
near = statistics.median(cells("fit", "B", best, "near"))
dg.callout(svg, X(best), Y(near), f"chosen h {best:g}: {near:+.1%}", dx=40, dy=8)
X, Y = panel(510, "recovered", "Reader accuracy (line: 99% bar)", "plaintext letters recovered (share)", (.96, 1.0),
             lambda v: f"{v:.0%}", "{:.2%}")
svg.line(510, Y(.99), 850, Y(.99), dg.WARN, 1); svg.text(846, Y(.99) + 13, "control fails below", size=10, anchor="end")
print("h near recovered")
for h in hs:
    print(h, f"{statistics.median(cells('fit', 'B', h, 'near')):+.1%} {statistics.median(cells('fit', 'B', h, 'recovered')):.2%}")
height = dg.footnote(svg, ["scripts/t521_nearest_spelling.py", "Greshko Naibbe tables", "Latin Bible, first 56,000 letters"], dg.host_specs(),
                     ["not a blind design: set up after T509 and T512"], 400, "github.com/nmoinvaz/voynich-log")
(out / "t521.svg").write_text(svg.finish(height))
