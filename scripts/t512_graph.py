"""Drift and near-repeats against r. Usage: t512_graph.py RESULTS_DIR (results/t512)"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as D  # noqa: E402

out = Path(sys.argv[1]); res = json.load(open(out / "t512.json"))
GRID = (.05, .1, .2, .4, .7)
X0, W, H = 70, 560, 250
PANELS = [("vocabulary drift", "drift rho", (-.1, .8), lambda t: t["drift"][0], lambda v: f"{v:+.1f}", lambda v: f"{v:+.3f}"),
          ("near-repeat excess", "near-repeat excess", (-.3, .4), lambda t: t["near"], lambda v: f"{v:+.0%}", lambda v: f"{v:+.1%}")]
runs = [("fit", "B", "circle", D.SERIES[0], "B, fit seeds 480-482", 1)]
if "chosen" in res:
    runs += [("verdict_runs", "B", "diamond", D.SERIES[1], "B, seeds 500-504", 1.07),
             ("verdict_runs", "A", "square", D.SERIES[2], "A held out, seeds 500-504", 1.14)]


def points(tag, L, get):
    by = {}
    for k, x in res.get(tag, {}).items():
        l, r, _ = k.split("|")
        if l == L and "traits" in x: by.setdefault(float(r), []).append(get(x["traits"]))
    return sorted(by.items())


svg = D.Svg(860)
D.caption(svg, 16, 24, f"Cipher tables revised at each new quire: {res['verdict']}",
          "Point = median over seeds, bar = range. r = share of table entries changed per quire; 0 is T509.")
for i, (_, _, shape, color, label, _) in enumerate(runs):
    D.marker(svg, shape, X0 + 6 + 190 * i, 62, color, label); svg.text(X0 + 16 + 190 * i, 66, label, size=11, fill=D.INK)
for p, (title, ylab, lim, get, yfmt, tip) in enumerate(PANELS):
    y = 100 + p * 340
    X, Y = D.axes(svg, X0, y, W, H, (-.03, .85), lim, "share of entries changed per quire, r", ylab,
                  xfmt=lambda v: f"{v:g}", yfmt=yfmt)
    for L, dash in (("B", "6 4"), ("A", "2 3")):
        v = get(res["voynich"][L]["t448"]) if "t448" in res["voynich"][L] else None
        svg.add(f'<line x1="{X0}" y1="{Y(v):.1f}" x2="{X0 + W}" y2="{Y(v):.1f}" stroke="{D.INK}" stroke-width="1.5" stroke-dasharray="{dash}"/>')
        svg.text(X0 + W + 6, Y(v) + (-2 if L == "B" else 10), f"Voynich {L} {tip(v)}", size=11, fill=D.INK)
    for tag, L, shape, color, label, off in runs:
        pts = points(tag, L, get)
        if tag == "fit":
            svg.add(f'<polyline points="{" ".join(f"{X(r):.1f},{Y(statistics.median(v)):.1f}" for r, v in pts)}" fill="none" stroke="{color}" stroke-width="2"/>')
        for r, v in pts:
            px = X(r * off)
            svg.line(px, Y(min(v)), px, Y(max(v)), color, 2)
            D.marker(svg, shape, px, Y(statistics.median(v)), color, f"{label}, r {r:g}: median {tip(statistics.median(v))}")
    pts = dict(points("fit", "B", get))
    mark = res.get("chosen", max(pts))
    D.callout(svg, X(mark), Y(statistics.median(pts[mark])),
              f"{'chosen' if 'chosen' in res else 'largest'} r = {mark:g}: {tip(statistics.median(pts[mark]))}", dx=30, dy=40 if p else 50)
    D.better_hint(svg, X0, y, W, H, "inside", label=f"more {'drift' if p == 0 else 'repeats'}")

print("tag | layout | r | drift rho | near")
for tag, L, *_ in runs:
    near = dict(points(tag, L, PANELS[1][3]))
    for r, v in points(tag, L, PANELS[0][3]):
        print(tag, L, r, f"{statistics.median(v):+.3f}", f"{statistics.median(near[r]):+.1%}", sep=" | ")
height = D.footnote(svg, ["scripts/t512_revised_tables.py", "Greshko Naibbe tables", "Latin Bible, first 60,000 words"], D.host_specs(),
                    [], 100 + 340 + H + 50, repo_url="github.com/nmoinvaz/voynich-log")
(out / "t512.svg").write_text(svg.finish(height))
