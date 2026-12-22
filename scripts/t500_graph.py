"""Graph of the T500 j_B grid. Usage: t500_graph.py RESULTS_DIR"""
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402

out = Path(sys.argv[1]); R = json.load(open(out / "t500.json"))
js = sorted(map(float, R["curve"])); C = R["curve"]; fit = R["chosen"]["B"]["j"]
V, col = R["voynich_edge"]["B"], dg.SERIES[0]
svg = dg.Svg(960)
dg.caption(svg, 60, 24, "Fitting only B's j matches its coupling but leaves 5 of 12 traits missed",
           "One chart drawn up in advance (A's r4), B's sheet, s .2, jump; seeds 455-459. Line: median. Points: seeds.")
panels = [(70, "Edge MI excess", "edge MI excess (bits)", (0, .6), "edges", "edge", lambda v: f"{v:.1f}"),
          (560, "T448 traits missed", "traits missed of 12 (lower is better)", (0, 9), "seeds", "misses", lambda v: f"{v:g}")]
for x, title, ylab, lim, pts, med, fmt in panels:
    y, w, h = 90, 340, 300
    svg.text(x, y - 14, title, size=12, fill=dg.INK)
    X, Y = dg.axes(svg, x, y, w, h, (.1, .65), lim, "probability j of following the chart, B", ylab, xfmt=lambda v: f"{v:g}", yfmt=fmt)
    if med == "edge":
        svg.add(f'<rect x="{x}" y="{Y(1.25 * V):.1f}" width="{w}" height="{Y(.75 * V) - Y(1.25 * V):.1f}" fill="{col}" fill-opacity="0.10"/>')
        svg.line(x, Y(V), x + w, Y(V), col, 1.5)
        svg.text(x + 6, Y(1.25 * V) - 5, f"Voynich B {V:+.3f}, 25% band", size=11)
    else:
        for level, label in ((4, "favored at 4 or fewer"), (7, "refuted at 7 or more")):
            svg.add(f'<line x1="{x}" y1="{Y(level):.1f}" x2="{x + w}" y2="{Y(level):.1f}" stroke="{dg.INK_SOFT}" stroke-dasharray="4 3"/>')
            svg.text(x + 6, Y(level) + (14 if level == 4 else -12), label, size=11)
    for a, b in zip(js, js[1:]):
        svg.line(X(a), Y(C[f"{a:.2f}"][med]), X(b), Y(C[f"{b:.2f}"][med]), col, 2)
    for v in js:
        for i, p in enumerate(C[f"{v:.2f}"][pts]):
            dg.marker(svg, "circle", X(v), Y(p), col, f"j {v:g}, seed {455 + i}: {p:.3f}" if med == "edge" else f"j {v:g}, seed {455 + i}: {p} missed")
    m = C[f"{fit:.2f}"][med]
    dg.callout(svg, X(fit), Y(m), f"fit: j = {fit:g}", dx=36, dy=40 if med == "edge" else 60)
print("j_B edge misses")
for v in js: print(f"{v:.2f} {C[f'{v:.2f}']['edge']:+.3f} {C[f'{v:.2f}']['misses']}")
height = dg.footnote(svg, ["scripts/t500_walk_bj.py"], dg.host_specs(), [], 440, "github.com/nmoinvaz/voynich-log")
(out / "t500.svg").write_text(svg.finish(height))
