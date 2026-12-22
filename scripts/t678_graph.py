"""T678: line-final m excess per hand, ZL3b and IT2a, with page bootstrap intervals.
Usage: python3 -B t678_graph.py RESULTS_DIR   (reads score_ZL3b.json, score_IT2a.json; writes t678.svg)"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g  # noqa: E402

R = Path(sys.argv[1])
S = {n: json.loads((R / f"score_{n}.json").read_text())["groups"] for n in ("ZL3b", "IT2a")}
hands = ["1", "2", "3", "5", "A-1"]
labels = ["hand 1", "hand 2", "hand 3", "hand 5*", "A without 1*"]
W, H, X0, Y0, PW, PH = 640, 420, 70, 80, 500, 240
svg = g.Svg(W)
svg.text(16, 24, "Line-final m excess in each hand", size=14, fill=g.INK, weight="bold")
svg.text(16, 42, "Item 8's centered excess, bars are page bootstrap 95%. Hands 1, 2 and 3 pass the gate (+.071 plant); * fail it.", size=10)
xm, ym = g.axes(svg, X0, Y0, PW, PH, (0.4, 5.6), (0, .45), "hand", "m excess at line ends (share of tokens)",
                xfmt=lambda v: "", yfmt=lambda v: f"{v:.2f}")
for i, lab in enumerate(labels, 1):
    svg.text(xm(i), Y0 + PH + 16, lab, size=11, fill=g.INK, anchor="middle")
svg.line(X0, ym(.071), X0 + PW, ym(.071), g.INK_SOFT)
svg.text(X0 + PW - 4, ym(.071) - 4, "gate plant +.071", size=10, anchor="end")
colors = dict(zip(S, g.SERIES))
g.legend(svg, W - 16, 64, [(n, colors[n]) for n in S])
for n, dx in zip(S, (-9, 9)):
    for i, h in enumerate(hands, 1):
        v = S[n][h]
        lo, hi = v["ci"]
        svg.line(xm(i) + dx, ym(lo), xm(i) + dx, ym(hi), colors[n], 2)
        g.marker(svg, "circle", xm(i) + dx, ym(v["excess"]), colors[n], f"{n} hand {h}: {v['excess']:+.3f}, z {v['z']:.1f}, {lo:+.3f} to {hi:+.3f}")
g.callout(svg, xm(1) - 9, ym(S["ZL3b"]["1"]["excess"]), "hand 1: +.076", dx=40, dy=-60)
g.callout(svg, xm(3) + 9, ym(S["IT2a"]["3"]["excess"]), "hand 3: +.242", dx=-50, dy=-10)
h = g.footnote(svg, ["ZL3b-n, IT2a-n", "t678_hands.py, 500 shuffles",
                     "pooled +.142"], g.host_specs(), ["hand 5 and A-1 have 36-39 line-end tokens"], Y0 + PH + 60)
(R / "t678.svg").write_text(svg.finish(h)); print("wrote", R / "t678.svg")
