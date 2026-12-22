"""Drift rho per seed, T522 beside T512's exploratory seeds. Usage: t522_graph.py RESULTS_DIR (results/t522)"""
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as D  # noqa: E402

out = Path(sys.argv[1]); res = json.load(open(out / "t522.json"))
old = json.load(open(out.parent / "t512" / "explore" / "strict_verdict.json"))
runs = [("T512 exploratory, seeds 500-504", "diamond", D.SERIES[-1], -.08,
         lambda L, i: old[f"{L}|0.05|{500 + i}"]["traits"]["drift"][0]),
        ("T522 registered, seeds 540-544", "circle", D.SERIES[0], .08,
         lambda L, i: res["runs"][f"{L}|0.05|{540 + i}"]["t448"]["drift"][0]),
        ("unrevised tables (r = 0), seeds 540-544", "square", D.SERIES[1], 0,
         lambda L, i: res["runs"][f"{L}|0|{540 + i}"]["t448"]["drift"][0])]
X0, Y0, W, H = 70, 100, 290, 300
svg = D.Svg(860)
D.caption(svg, 16, 24, "Vocabulary drift with strict revised tables, r = 0.05",
          "Each mark is one seed. Drift matches the Voynich when rho is at least 0.1 with p < 0.01.")
for i, (label, shape, color, *_) in enumerate(runs):
    D.marker(svg, shape, 22 + (0, 230, 450)[i], 62, color, label); svg.text(32 + (0, 230, 450)[i], 66, label, size=11, fill=D.INK)
print("section | series | drift rho per seed")
for p, L in enumerate("AB"):
    x0 = X0 + p * (W + 120)
    X, Y = D.axes(svg, x0, Y0, W, H, (.5, 5.5), (-.1, .7), f"section {L}: seed, in order within its five", "drift rho",
                  xfmt=lambda v: f"{v:g}" if v == int(v) else "", yfmt=lambda v: f"{v:+.1f}")
    v = res["voynich"][L]["t448"]["drift"][0]
    for level, label, dash in ((v, f"Voynich {L} {v:+.3f}", "6 4"), (.1, "threshold +0.1", "2 3")):
        svg.add(f'<line x1="{x0}" y1="{Y(level):.1f}" x2="{x0 + W}" y2="{Y(level):.1f}" stroke="{D.INK}" stroke-width="1.5" stroke-dasharray="{dash}"/>')
        svg.text(x0 + W - 4, Y(level) + 13, label, size=11, fill=D.INK, anchor="end")
    for label, shape, color, off, get in runs:
        ys = [get(L, i) for i in range(5)]
        for i, y in enumerate(ys): D.marker(svg, shape, X(i + 1 + off), Y(y), color, f"{label}, section {L}: {y:+.3f}")
        print(L, label, " ".join(f"{y:+.3f}" for y in ys), sep=" | ")
    D.better_hint(svg, x0, Y0, W, H, "inside", label="more drift")
    n = res["drift_matched"][L]
    svg.text(x0 + 8, Y0 + 16, f"registered seeds matching: {n} of 5", size=11, fill=D.INK, weight="bold")
height = D.footnote(svg, ["scripts/t522_strict_tables.py", "scripts/t512_explore.py strict arm", "Latin Bible, first 60,000 words"],
                    D.host_specs(), [], Y0 + H + 55, repo_url="github.com/nmoinvaz/voynich-log")
(out / "t522.svg").write_text(svg.finish(height))
