"""Decile ratios of Voynich A, B and the three planted texts (B halves, mean of 20). Usage: t508_graph.py RESULTS_DIR (results/t508)"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402

out = Path(sys.argv[1]); c = json.loads((out / "control.json").read_text())
EXP_MIN = 5
def masked(st):
    return {cut: [[r if e >= EXP_MIN else None, e] for r, e in st[cut]] for cut in ("type", "mass")}


series = [("Voynich A", masked(c["voynich"]["A"]["stats"]), "circle", dg.SERIES[0]), ("Voynich B", masked(c["voynich"]["B"]["stats"]), "circle", dg.SERIES[1])]
shapes = ["square", "diamond", "triangle"]
for i, (lang, reps) in enumerate(c["targets"].items()):
    mean = {}
    for cut in ("type", "mass"):
        mean[cut] = []
        for d in range(10):
            xs = [r[1]["stats"][cut][d] for r in reps]
            e = statistics.mean(x[1] for x in xs); v = [x[0] for x in xs if x[0] is not None]
            mean[cut].append([statistics.mean(v) if v and e >= EXP_MIN else None, e])
    series.append((f"planted {lang}", mean, shapes[i], dg.SERIES[2 + i]))
PANELS = [("type", "decile of word types by frequency rank (equal numbers of types)", 4, 60), ("mass", "decile of word types by frequency rank (equal numbers of tokens)", 10, 530)]
W, Y0, PH, PW = 1000, 110, 330, 380
svg = dg.Svg(W)
dg.caption(svg, 60, 24, "The Voynich's mid-frequency words repeat more than a shuffle; the weak plants' do not",
           "Share of short-range repeats in each frequency decile over its share under a within-page shuffle. Deciles with fewer than 5 expected repeats are left out.")
dg.legend(svg, W - 40, 80, [(n, col) for n, _, _, col in series])
print("| text | cut | " + " | ".join(f"d{d}" for d in range(1, 11)) + " |\n|---|---|" + "---:|" * 10)
for cut, xlabel, nd, X0 in PANELS:
    X, Y = dg.axes(svg, X0, Y0, PW, PH, (.5, nd + .5), (0, 2.5), xlabel, "ratio to shuffle (1 = chance)",
                   xfmt=lambda v: str(int(v)) if abs(v - round(v)) < 1e-9 and 1 <= v <= nd else "", yfmt=lambda v: f"{v:.1f}")
    svg.add(f'<line x1="{X0}" y1="{Y(1):.1f}" x2="{X0 + PW}" y2="{Y(1):.1f}" stroke="{dg.INK_SOFT}" stroke-width="1" stroke-dasharray="2 4"/>')
    for name, st, shape, color in series:
        pts = [(d + 1, st[cut][d][0]) for d in range(nd) if st[cut][d][0] is not None]
        if len(pts) > 1:
            svg.add(f'<polyline points="{" ".join(f"{X(d):.1f},{Y(min(r, 2.45)):.1f}" for d, r in pts)}" fill="none" stroke="{color}" stroke-width="1.5" stroke-opacity="0.6"/>')
        for d, r in pts:
            dg.marker(svg, shape, X(d), Y(min(r, 2.45)), color, f"{name}, {cut} decile {d}: ratio {r:.2f} ({st[cut][d - 1][1]:.0f} expected repeats)")
        print(f"| {name} | {cut} | " + " | ".join(f"{x[0]:.2f}" if x[0] is not None else "-" for x in st[cut]) + " |")
height = dg.footnote(svg, ["scripts/t508_screen.py", "planted texts: 2-letter chunks, plants in plant.json, mean of 20 held-out halves", "ratios above 2.45 drawn at the top edge", "Voynich ratios from the full A and B texts"],
                     dg.host_specs(), [], Y0 + PH + 60, "https://github.com/nmoinvaz/voynich-log")
(out / "t508.svg").write_text(svg.finish(height))
