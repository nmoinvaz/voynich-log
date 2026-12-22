"""A near-repeat excess against h: fit seeds, verdict seeds, T533's h .4 and the Voynich. Usage: t545_graph.py RESULTS"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as D  # noqa: E402

RES = Path(sys.argv[1])
new, old = (json.loads((RES / p).read_text()) for p in ("t545/t545.json", "t533/t533.json"))
R, V, H = new["runs"], new["voynich"]["near"], new["chosen"]
fit = {h: [R[f"bible|{h}|{s}"]["near"] for s in range(480, 483)] for h in (.1, .2, .3)}
SETS = [("Latin, fit seeds 480-482", [(h, v) for h, vs in fit.items() for v in vs], D.SERIES[0], "circle", -.006),
        ("Latin, verdict seeds 670-674", [(H, R[f"bible|{H}|{s}"]["near"]) for s in range(670, 675)], D.SERIES[1], "diamond", .006),
        ("Italian, verdict seeds 670-674", [(H, R[f"italian|{H}|{s}"]["near"]) for s in range(670, 675)], D.SERIES[2], "triangle", .013),
        ("Latin, T533 at h .4 (600-604)", [(.4, old["verdict_runs"][f"A|0.4|{s}"]["near"]) for s in range(600, 605)], D.SERIES[-1], "square", 0)]
W, H_, X0, Y0 = 620, 330, 70, 110
svg = D.Svg(780)
D.caption(svg, 16, 24, "Currier A near-repeat excess rises with the nearest-card habit",
          "One marker per seed; the line joins fit medians. Voynich A is +24.9%; the shaded band is the T448 match.")
X, Y = D.axes(svg, X0, Y0, W, H_, (.05, .45), (-.05, .65), "habit chance h", "near-repeat excess",
              xfmt=lambda v: f"{v:.1f}", yfmt=lambda v: f"{v:+.0%}")
tol = max(.25 * V, .05)
svg.add(f'<rect x="{X0}" y="{Y(V + tol):.1f}" width="{W}" height="{Y(V - tol) - Y(V + tol):.1f}" fill="{D.GRID}" fill-opacity="0.6"/>')
svg.line(X0, Y(V), X0 + W, Y(V), D.INK, 1.5)
svg.text(X0 + 6, Y(V) - 5, f"Voynich A {V:+.1%}", size=11, fill=D.INK)
meds = [(h, statistics.median(v)) for h, v in fit.items()]
for (a, p), (b, q) in zip(meds, meds[1:]): svg.line(X(a), Y(p), X(b), Y(q), D.SERIES[0], 2)
print("set | h | near-repeat excess")
for name, pts, color, shape, dx in SETS:
    for h, v in pts: D.marker(svg, shape, X(h + dx), Y(v), color, f"{name}, h {h}: {v:+.1%}")
    for h in sorted({h for h, _ in pts}): print(name, h, " ".join(f"{v:+.1%}" for x, v in pts if x == h), sep=" | ")
for i, (name, _, color, shape, _) in enumerate(SETS):
    x, y = X0 + 20, Y0 + 18 + 18 * i
    D.marker(svg, shape, x, y, color, name); svg.text(x + 12, y + 4, name, size=11)
D.callout(svg, X(H), Y(statistics.median(fit[H])), f"chosen h {H}", dx=30, dy=62)
height = D.footnote(svg, ["scripts/t545_a_habit.py (h .1-.3), t533_edge_card.py (h .4)",
                          "reader letter model: each plaintext's own work, apart from the enciphered letters"],
                    D.host_specs(), [], Y0 + H_ + 60, repo_url="github.com/nmoinvaz/voynich-log")
(RES / "t545/t545.svg").write_text(svg.finish(height))
