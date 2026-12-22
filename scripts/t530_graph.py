"""Edge excess and drift rho per seed: r 0, T522 strict and T530. Usage: t530_graph.py RESULTS_DIR (results/t530)"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as D  # noqa: E402

out = Path(sys.argv[1]); res = json.load(open(out / "t530.json"))
ARMS = [("t530", "T530: edges kept, r .05", "circle", D.SERIES[0]), ("t522", "T522 strict, r .05", "diamond", D.SERIES[1]),
        ("r0", "unrevised tables, r 0", "square", D.SERIES[-1])]
PANELS = [("edge excess (bits), higher is more coupling", lambda x: x["gates"]["edge"], (0, .3), lambda v: f"{v:.2f}"),
          ("drift rho, higher is more drift", lambda x: x["t448"]["drift"][0], (-.1, .7), lambda v: f"{v:+.1f}")]
W, H, Y0 = 250, 300, 100
svg = D.Svg(940)
D.caption(svg, 16, 24, "Junction coupling and vocabulary drift when revisions keep each spelling's edges",
          "Each mark is one seed (590-594), bars are medians. Dashed line: the Voynich section.")
for i, (_, label, shape, color) in enumerate(ARMS):
    D.marker(svg, shape, 22 + 230 * i, 62, color, label); svg.text(32 + 230 * i, 66, label, size=11, fill=D.INK)
print("measure | section | arm | per seed | median")
for p, (ylabel, get, rng, fmt) in enumerate(PANELS):
    x0 = 70 + p * (W + 210)
    X, Y = D.axes(svg, x0, Y0, W, H, (.5, 2.5), rng, "manuscript section", ylabel,
                  yfmt=fmt,
                  xfmt=lambda v: f"{'AB'[int(v) - 1]} (Voynich {get(res['voynich']['AB'[int(v) - 1]]):+.3f})" if v in (1, 2) else "")
    for i, L in enumerate("AB"):
        v = get(res["voynich"][L])
        svg.add(f'<line x1="{X(i + .62):.1f}" y1="{Y(v):.1f}" x2="{X(i + 1.38):.1f}" y2="{Y(v):.1f}" stroke="{D.INK}" stroke-width="1.5" stroke-dasharray="6 4"/>')
        for k, (arm, label, shape, color) in enumerate(ARMS):
            ys = [get(res["runs"][f"{arm}|{L}|{s}"]) for s in range(590, 595)]
            cx = X(i + 1 + (k - 1) * .28); m = statistics.median(ys)
            svg.add(f'<line x1="{cx - 11:.1f}" y1="{Y(m):.1f}" x2="{cx + 11:.1f}" y2="{Y(m):.1f}" stroke="{color}" stroke-width="3"/>')
            for j, y in enumerate(ys):
                D.marker(svg, shape, cx + (j - 2) * 6, Y(y), color, f"{label}, section {L}, seed {590 + j}: {y:+.3f}")
            print(ylabel.split(",")[0], L, arm, " ".join(f"{y:+.3f}" for y in ys), f"{m:+.3f}", sep=" | ")
    if p:
        svg.add(f'<line x1="{x0}" y1="{Y(.1):.1f}" x2="{x0 + W}" y2="{Y(.1):.1f}" stroke="{D.INK}" stroke-dasharray="2 3"/>')
        svg.text(x0 + W + 4, Y(.1) + 4, "match threshold", size=10, fill=D.INK)
    D.better_hint(svg, x0, Y0, W, H, "right", label="more")
height = D.footnote(svg, ["scripts/t530_edge_revisions.py", "Latin Bible, first 60,000 words"], D.host_specs(), [],
                    Y0 + H + 55, repo_url="github.com/nmoinvaz/voynich-log")
(out / "t530.svg").write_text(svg.finish(height))
