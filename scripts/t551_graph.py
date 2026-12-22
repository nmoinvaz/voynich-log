"""A near-repeat excess and types per 10k against h, deck s 0 (T545) and s 2 (T551). Usage: t551_graph.py RESULTS"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as D  # noqa: E402

RES = Path(sys.argv[1])
new, old, older = (json.loads((RES / p).read_text()) for p in ("t551/t551.json", "t545/t545.json", "t533/t533.json"))
R, V, H = new["runs"], new["voynich"], new["chosen"]
near, types = (lambda x: x["near"]), (lambda x: x["t448"]["types"])


def pick(runs, fmt, hs, seeds): return [(h, runs[fmt.format(h, s)]) for h in hs for s in seeds if fmt.format(h, s) in runs]


SETS = [("s 0, Latin (T545; h .4 from T533)",
         pick(old["runs"], "bible|{}|{}", (.1, .2, .3), (*range(480, 483), *range(670, 675)))
         + pick(older["verdict_runs"], "A|{}|{}", (.4,), range(600, 605)), D.SERIES[1], "square", -.008),
        ("s 2, Latin (T551)", pick(R, "bible|{}|{}", (.1, .2, .3, .4), (*range(480, 483), *range(720, 725))), D.SERIES[0], "circle", 0),
        ("s 2, Italian verdict seeds (T551)", pick(R, "italian|{}|{}", (.1, .2, .3, .4), range(720, 725)), D.SERIES[2], "triangle", .008)]
PANELS = [("near-repeat excess", near, (-.05, .65), lambda v: f"{v:+.0%}", max(.25 * V["near"], .05), f"Voynich A {V['near']:+.1%}"),
          ("word types per 10k tokens", types, (2500, 4200), lambda v: f"{v:,.0f}", .1 * types(V), f"Voynich A {types(V):,.0f}")]
X0, W, H_, TOP, GAP = 70, 620, 250, 110, 70
svg = D.Svg(780)
D.caption(svg, 16, 24, "Currier A: the concentrated deck lowers word types; the habit sets near-repeats",
          "One marker per seed; lines join Latin medians. Shaded bands are the T448 match to Voynich A.")
for p, (label, f, rng, fmt, tol, note) in enumerate(PANELS):
    y0 = TOP + p * (H_ + GAP)
    X, Y = D.axes(svg, X0, y0, W, H_, (.05, .45), rng, "habit chance h", label, xfmt=lambda v: f"{v:.1f}", yfmt=fmt)
    ref = f(V)
    svg.add(f'<rect x="{X0}" y="{Y(ref + tol):.1f}" width="{W}" height="{Y(ref - tol) - Y(ref + tol):.1f}" fill="{D.GRID}" fill-opacity="0.6"/>')
    svg.line(X0, Y(ref), X0 + W, Y(ref), D.INK, 1.5)
    svg.text(X0 + W - 6, Y(ref) - 5, note, size=11, anchor="end")
    print(f"\nset | h | {label}, per seed")
    for i, (name, pts, color, shape, dx) in enumerate(SETS):
        hs = sorted({h for h, _ in pts})
        meds = [(h, statistics.median(f(x) for g, x in pts if g == h)) for h in hs]
        if "Italian" not in name:
            for (a, u), (b, v) in zip(meds, meds[1:]): svg.line(X(a + dx), Y(u), X(b + dx), Y(v), color, 2)
        for h, x in pts: D.marker(svg, shape, X(h + dx), Y(f(x)), color, f"{name}, h {h}: {fmt(f(x))}")
        for h in hs: print(name, h, " ".join(fmt(f(x)) for g, x in pts if g == h), sep=" | ")
        if not p:
            D.marker(svg, shape, X0 + 20, y0 + 18 + 18 * i, color, name); svg.text(X0 + 32, y0 + 22 + 18 * i, name, size=11)
    at = statistics.median(f(x) for g, x in SETS[1][1] if g == H)
    D.callout(svg, X(H), Y(at), f"chosen h {H}", dx=30, dy=40)
height = D.footnote(svg, ["s 0: scripts/t545_a_habit.py, t533_edge_card.py (f .06)", "s 2: scripts/t551_a_same_deck.py (T535's settings, f .08)"],
                    D.host_specs(), [], TOP + 2 * H_ + GAP + 60, repo_url="github.com/nmoinvaz/voynich-log")
(RES / "t551/t551.svg").write_text(svg.finish(height))
