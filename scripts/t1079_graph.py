"""T1079: draw the replayed drop per seed and the two Voynich drops to results/t1079/drops.svg."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import data_graphs as g  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "results/t1079"
A = json.loads((OUT / "replay/arms.json").read_text())["arms"]
T = json.loads((OUT / "replay/t582.json").read_text())

svg = g.Svg(820)
g.caption(svg, 20, 24, "Replayed T582: word-type overlap lost across a paragraph start",
          "Drop = Jaccard within a paragraph minus across a start. 20 seeds per Latin arm, bar = 5th to 95th percentile.")
x, y, w, h = 220, 80, 510, 220
rows = {4: "Latin, new chapter", 3: "Latin, running text", 2: "Voynich B", 1: "Voynich A (13 across pairs)"}
xm, ym = g.axes(svg, x, y, w, h, (-0.045, 0.07), (0.3, 4.7), "drop in Jaccard overlap", "text laid in B's layout",
                xfmt=lambda v: f"{v:+.2f}" if v else "0", yfmt=lambda v: rows.get(v, ""))
for arm, row, color in (("b", 4, g.SERIES[1]), ("a", 3, g.SERIES[0])):
    s = T["sm"][arm]
    svg.line(xm(s["p5"]), ym(row) + 18, xm(s["p95"]), ym(row) + 18, color, 3)
    for r in A[arm]:
        g.marker(svg, "circle", xm(r["drop"]), ym(row) + (r["seed"] % 5 - 2) * 5, color,
                 f"{rows[row]}, seed {r['seed']}: {r['drop']:+.4f}, p {r['p']:.4f}")
for L, row in (("B", 2), ("A", 1)):
    v = T["voynich"][L]
    g.marker(svg, "diamond", xm(v["drop"]), ym(row), g.SERIES[2], f"Voynich {L}: {v['drop']:+.4f}, p {v['p']:.4f}")
    side, anchor = (-12, "end") if L == "B" else (12, "start")
    svg.text(xm(v["drop"]) + side, ym(row) + 4, f"{v['drop']:+.4f}", size=11, fill=g.INK, anchor=anchor, tabular=True)
B = T["voynich"]["B"]["drop"]
g.callout(svg, xm(B), ym(2), "inside running text's range", dx=60, dy=10)
g.better_hint(svg, x, y, w, h, "axis", label="more change")
height = g.footnote(svg, ["scripts/t582_vocab.py, replayed by T1079"], g.host_specs(), [], y + h + 40,
                    "https://github.com/nmoinvaz/voynich-log")
(OUT / "drops.svg").write_text(svg.finish(height))

print("| Text | Drop (P5 / median / P95 or single value) |\n|---|---|")
for arm, name in (("b", "Latin, new chapter"), ("a", "Latin, running text")):
    s = T["sm"][arm]
    print(f"| {name} | {s['p5']:+.4f} / {s['p50']:+.4f} / {s['p95']:+.4f} |")
for L in "BA":
    print(f"| Voynich {L} | {T['voynich'][L]['drop']:+.4f} |")
