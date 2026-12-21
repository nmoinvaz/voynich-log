"""Lag 1-10 same-word ratios: Voynich A and B against the planted positive control. Usage: t471_plot.py RESULTS_DIR"""
import json, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import data_graphs as G

out = Path(sys.argv[1]); c = json.load(open(out / "control.json")); reps = c["bible"]
planted = lambda part: [statistics.mean(r[part][0][i] for r in reps) for i in range(10)]
series = [("Voynich A", c["voynich"]["A"][0]), ("Voynich B", c["voynich"]["B"][0]),
          ("planted Latin, A size", planted("a")), ("planted Latin, B size", planted("b"))]
svg = G.Svg(760)
svg.text(24, 28, "Same-word repeats: a planted habit text misses its own 15% rule", size=14, fill=G.INK)
svg.text(24, 46, "Planted: Latin 2-letter chunks, k=8, p=.8, W=10, mean of 20 runs. Control failed, so no language pair was scored.", size=11)
G.legend(svg, 736, 68, [(n, G.SERIES[i]) for i, (n, _) in enumerate(series)])
x, y, w, h = 70, 84, 640, 300
X, Y = G.axes(svg, x, y, w, h, (0.5, 10.5), (0, 6), "lag (words)", "same-word rate / page shuffle", xfmt=lambda v: f"{v:g}", yfmt=lambda v: f"{v:g}")
svg.line(x, Y(1), x + w, Y(1), G.INK_SOFT)
svg.text(x + w - 4, Y(1) + 14, "1 = shuffled page", size=10, anchor="end")
for i, (name, v) in enumerate(series):
    col = G.SERIES[i]
    for k in range(9):
        svg.line(X(k + 1), Y(v[k]), X(k + 2), Y(v[k + 1]), col, 2)
    for k in range(10):
        G.marker(svg, "circle", X(k + 1), Y(v[k]), col, f"{name}, lag {k + 1}: {v[k]:.2f}")
    print(name, " ".join(f"{a:.2f}" for a in v))
G.callout(svg, X(2), Y(series[2][1][1]), "the habit repeats about 3x more than the Voynich", dx=34, dy=72)
G.callout(svg, X(5), Y(series[1][1][4]), "Voynich A is 29% above B here", dx=24, dy=42)
h2 = G.footnote(svg, ["scripts/t471_repeat_habit.py", "ZL3b-n paragraph words", "Latin Bible"], "",
                ["control failed: true settings survive 1 of 20 runs"], y + h + 50)
(out / "t471_lags.svg").write_text(svg.finish(h2))
