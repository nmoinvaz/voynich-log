"""T751: IT2a's join rate against ZL's doubtful rate by glyph-pair class."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t1218/replay"
score = json.loads((out / "score_All.json").read_text())
gate = (out / "gate.md").read_text().strip().splitlines()[-1]
pairs = [p for p in score["pairs"] if p["gaps"] >= 30]
svg = g.Svg(855)
svg.text(18, 26, "Where IT2a joins words follows where ZL doubts them", 18, g.INK, weight="bold")
svg.text(18, 50, "One point per glyph-pair class with at least 30 ZL gaps on matched lines. The gate failed (15/20), so this is descriptive.")
g.legend(svg, 815, 76, [("IT2a observed", g.SERIES[0]), ("Exchange within line", g.SERIES[9])])
box = (90, 100, 650, 400)
x, y = g.axes(svg, *box, (0, 50), (0, 50), "ZL doubtful gaps (% of ZL gaps in class)", "IT2a joins (% of ZL gaps in class)",
              xfmt=lambda v: f"{v:.0f}", yfmt=lambda v: f"{v:.0f}")
g.better_hint(svg, *box, "axis", label="more doubt")
print("| Left | Right | ZL gaps | ZL doubtful % | IT2a join % | Exchange join % |\n|---|---|---|---|---|---|")
for p in sorted(pairs, key=lambda p: -p["doubtful"]):
    d, j, e = 100*p["doubtful"], 100*p["join"], 100*p["expected"]
    name = f"{p['left']} → {p['right']} · {p['gaps']} gaps"
    g.marker(svg, "square", x(d), y(e), g.SERIES[9], f"{name} · exchange {e:.1f}%")
    g.marker(svg, "circle", x(d), y(j), g.SERIES[0], f"{name} · ZL {d:.1f}% · IT2a joins {j:.1f}%")
    print(f"| {p['left']} | {p['right']} | {p['gaps']} | {d:.1f} | {j:.1f} | {e:.1f} |")
top = max(pairs, key=lambda p: p["join"])
g.callout(svg, x(100*top["doubtful"]), y(100*top["join"]), "Highest join rate", dx=-110, dy=-20)
svg.text(18, 566, f"Spearman {score['primary']['rho']:+.3f} over {score['primary']['kept']} classes; exchange within line {score['primary']['null']:+.3f}. {gate}", 12, g.INK)
height = g.footnote(svg, ["ZL3b-n · IT2a-n", "t751_join.py · seed 751"], g.host_specs(),
                    ["Gate failed, so the call is untestable. Exchange keeps each line's join count."],
                    582, "https://github.com/nmoinvaz/voynich-log")
(out / "t751.svg").write_text(svg.finish(height))
