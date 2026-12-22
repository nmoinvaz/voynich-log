"""T668: O/E of each of T658's seven pairs in each testable hand, ZL3b.
Usage: python3 -B t668_graph.py RESULTS_DIR   (reads score_ZL3b.json; writes t668.svg)"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g  # noqa: E402

R = Path(sys.argv[1])
s = json.loads((R / "score_ZL3b.json").read_text())["groups"]
pairs = ["y>o", "y>d", "o>q", "d>q", "s>q", "q>ch", "q>sh"]
W, H, X0, Y0, PW, PH = 640, 420, 70, 80, 500, 240
svg = g.Svg(W)
svg.text(16, 24, "The seven opening pairs in each hand", size=14, fill=g.INK, weight="bold")
svg.text(16, 42, "O/E within paragraphs, ZL3b. Hands 1, 2 and 3 passed the gate. Totals: p = .0001 in all three.", size=10)
xm, ym = g.axes(svg, X0, Y0, PW, PH, (0.4, 7.6), (0, 3), "pair (upper line above lower line)", "O/E",
                xfmt=lambda v: "", yfmt=lambda v: f"{v:g}")
for i, name in enumerate(pairs, 1):
    svg.text(xm(i), Y0 + PH + 16, name, size=11, fill=g.INK, anchor="middle")
svg.line(X0, ym(1), X0 + PW, ym(1), g.INK_SOFT)
hands = ["1", "2", "3"]
colors = dict(zip(hands, g.SERIES))
g.legend(svg, W - 16, 64, [(f"hand {h}", colors[h]) for h in hands])
for h, dx in zip(hands, (-14, 0, 14)):
    v = s[h]
    for i, (o, e) in enumerate(zip(v["counts"], v["expected"]), 1):
        g.marker(svg, "circle", xm(i) + dx, ym(o / e), colors[h], f"hand {h}, {pairs[i - 1]}: O {o}, E {e:.1f}, O/E {o / e:.2f}")
g.callout(svg, xm(1), ym(s["3"]["counts"][0] / s["3"]["expected"][0]), "hand 3: y>o at 1.00", dx=40, dy=70)
g.better_hint(svg, X0, Y0, PW, PH, "right", label="stronger tie")
tot = ", ".join(f"hand {h} {s[h]['total'] / s[h]['exp_total']:.2f}" for h in hands)
h = g.footnote(svg, ["ZL3b-n, hands from $H", "scripts/t668_hands.py, Random(668), 10,000 shuffles", f"total O/E: {tot}"],
               g.host_specs(), [], Y0 + PH + 60)
(R / "t668.svg").write_text(svg.finish(h)); print("wrote", R / "t668.svg")
for h in hands:
    print(h, [f"{o / e:.2f}" for o, e in zip(s[h]["counts"], s[h]["expected"])])
