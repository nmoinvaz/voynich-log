"""Near-repeat and edge excess against h for each k, with T525's card reading and the Voynich. Usage: t532_graph.py RESULTS_DIR (results/t532)"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402

out = Path(sys.argv[1]); R = json.load(open(out / "t532.json")); C = json.load(open(out.parent / "t525/t525.json"))
near, edge = (lambda x: x["near"]), (lambda x: x["gates"]["edge"])
med = statistics.median


def cell(L, k, h):
    r = [R["runs"].get(f"{k}|{h}|{L}|{i}") for i in range(480, 483)]
    return None if None in r else r


def card(L, h):
    tag = "fit" if L == "B" else "verdict_runs"
    return [x for j, x in C[tag].items() if (p := j.split("|"))[:2] == ["card", L] and float(p[2]) == h]


def series(L):
    one = cell(L, 1, 0)
    s = [(f"k {k}: spellings inside the chart's table", col, shape, [(h, cell(L, k, h)) for h in (0, .25, .5) if cell(L, k, h)])
         for k, col, shape in ((2, dg.SERIES[0], "circle"), (3, dg.SERIES[1], "square"))]
    hs = (0, .25, .5) if L == "B" else (.5,)
    s.append(("T525: one spelling, habit takes the card's place" + ("" if L == "B" else " (seeds 560-564)"), dg.SERIES[2], "diamond",
              [(h, card(L, h)) for h in hs]))
    s.append(("k 1: one spelling (no choice)", dg.SERIES[-1], "triangle", [(0, one)] if one else []))
    return s


def span(values):
    lo, hi = min(values), max(values); pad = (hi - lo) * .15
    return lo - pad, hi + pad


svg = dg.Svg(900)
dg.caption(svg, 60, 24, "Several spellings per letter, chosen by the nearest recent word",
           "Medians of seeds 480-482 against the chance h that the habit takes the scribe.")
for k, (name, col, shape, _) in enumerate(series("B")):
    dg.marker(svg, shape, 560, 56 + 16 * k, col, name)
    svg.text(574, 60 + 16 * k, name, size=11, fill=dg.INK)
for row, L in enumerate("BA"):
    V = R["voynich"][L]; ss = series(L); top = 160 + 320 * row
    for x, get, title, ylab, yfmt, target, tip in (
            (70, near, "near-repeat excess", "near-repeat excess (share of shuffled)", lambda v: f"{v:+.0%}", V["near"], "{:+.1%}"),
            (510, edge, "edge MI excess (junction coupling)", "edge MI excess (bits)", lambda v: f"{v:.2f}", V["gates"]["edge"], "{:+.3f}")):
        lines = [(name, col, shape, [(h, med(map(get, r))) for h, r in pts]) for name, col, shape, pts in ss]
        lim = span([v for *_, pts in lines for _, v in pts] + [target, 0])
        svg.text(x, top - 14, f"Cipher {L}{' (held out)' if L == 'A' else ''}: {title}", size=11, fill=dg.INK)
        X, Y = dg.axes(svg, x, top, 340, 240, (-.05, .55), lim, "h, chance of taking the nearest spelling", ylab,
                       xfmt=lambda v: f"{v:g}", yfmt=yfmt)
        svg.line(x, Y(target), x + 340, Y(target), dg.WARN, 1.5)
        svg.text(x + 40, Y(target) - 5, f"Voynich {L} {tip.format(target)}", size=10)
        for name, col, shape, pts in lines:
            for (a, u), (b, v) in zip(pts, pts[1:]): svg.line(X(a), Y(u), X(b), Y(v), col, 2)
            for h, v in pts: dg.marker(svg, shape, X(h), Y(v), col, f"{name}, h {h}: {tip.format(v)}")
        if L == "B" and get is near:
            v = dict(lines[0][3])[.5]
            dg.callout(svg, X(.5), Y(v), f"k 2, h .5: {tip.format(v)}", dx=-90, dy=-30)
        if L == "B" and get is edge:
            v = dict(lines[1][3])[0]
            dg.callout(svg, X(0), Y(v), f"lost at h 0 already: k 3 {tip.format(v)}", dx=40, dy=26)
print("layout series h near edge")
for L in "BA":
    for name, _, _, pts in series(L):
        for h, r in pts: print(L, name, h, f"{med(map(near, r)):+.1%} {med(map(edge, r)):+.3f}")
height = dg.footnote(svg, ["scripts/t532_multi_spelling.py; t525_table_nearest.py", "Greshko Naibbe tables plus drawn spellings", "Latin Bible, first 56,000 letters"],
                     dg.host_specs(), ["one draw of the new spellings", "new spellings lengthen words"], 760, "github.com/nmoinvaz/voynich-log")
(out / "t532.svg").write_text(svg.finish(height))
