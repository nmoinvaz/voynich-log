"""T526 graph: slot-regular type share against the run-together rate. Usage: t526_graph.py"""
import json
from pathlib import Path
import data_graphs as D

RES = Path(__file__).resolve().parent.parent / "results/t1074/replay"
data = json.loads((RES / "t526.json").read_text())
svg = D.Svg(900)
svg.text(16, 24, "Running words together lowers the share of slot-regular word types", size=14, fill=D.INK, weight="bold")
svg.text(16, 42, "Types that fit Zattera's 12 slots. Cipher: median and range of seeds 570-574. Token count equals the Voynich section's.", size=11)
D.legend(svg, 884, 64, [("deck s 2", D.SERIES[0]), ("deck s 0 (Greshko), f 0 only", D.SERIES[1]), ("Voynich", D.SERIES[9])])
W, H, Y = 340, 300, 100
for i, L in enumerate("AB"):
    x = 70 + i * 430
    svg.text(x, Y - 10, f"Section {L}, q {'.50' if L == 'A' else '.70'}", size=12, fill=D.INK)
    X, Ym = D.axes(svg, x, Y, W, H, (-.015, .165), (30, 90), "run-together rate f", "slot-regular types (%)", xfmt=lambda v: f"{v:.2f}")
    voy = data["voynich"][L]["typ_R"]
    svg.line(x, Ym(voy), x + W, Ym(voy), D.SERIES[9], 2)
    svg.text(x + 4, Ym(voy) - 6, f"Voynich {voy:.1f}%", size=11, fill=D.INK)
    pts = []
    for s, fs, shape, color in ((2, (0, .06, .15), "circle", D.SERIES[0]), (0, (0,), "square", D.SERIES[1])):
        for f in fs:
            m = data["median"][f"{L}|{s}|{f}"]["typ_R"]
            seeds = [data["seeds"][f"{L}|{s}|{f}|{k}"]["typ_R"] for k in range(570, 575)]
            svg.line(X(f), Ym(min(seeds)), X(f), Ym(max(seeds)), color, 2)
            if s == 2: pts.append((X(f), Ym(m)))
            D.marker(svg, shape, X(f), Ym(m), color, f"{L}, s {s}, f {f}: {m:.1f}% ({min(seeds):.1f} to {max(seeds):.1f})")
            svg.text(X(f) + (9 if s else 0), Ym(m) + (-8 if s else 20), f"{m:.1f}", size=11, fill=D.INK, anchor="start" if s else "middle", tabular=True)
    for a, b in zip(pts, pts[1:]): svg.line(*a, *b, D.SERIES[0], 2)
    D.callout(svg, *pts[-1], f"-{data['fall'][L]:.1f} points from f 0", dx=-50, dy=26 if L == "A" else 16)
    D.better_hint(svg, x, Y, W, H, "inside", label="more irregular", reverse=True)
height = D.footnote(svg, ["scripts/t526_fusion_types.py, classifier t463_slots, Latin plaintext"], D.host_specs(), [], Y + H + 40,
                    repo_url="github.com/nmoinvaz/voynich-log")
(RES / "t526.svg").write_text(svg.finish(height))
for k, v in data["median"].items(): print(k, round(v["typ_R"], 1))
