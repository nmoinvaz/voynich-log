"""Compare unanimous lines with the rest of each eligible ZL sample."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t1211/replay"
data = [[s.strip() for s in r.split("|")[1:-1]] for r in (out / "tables.md").read_text().splitlines()
        if r.startswith(("| A |", "| B |"))]
groups = {"Main": "Continuing last", "First": "Continuing first", "Final": "Paragraph last"}
if len(data) != 12 or any(r[9] != "descriptive" for r in data):
    raise ValueError("check gate and inventory")
svg = g.Svg(855)
svg.text(18, 26, "Word length on lines with unanimous readings", 18, g.INK, weight="bold")
svg.text(18, 50, "Descriptive only. Every sample fell below the required 16 detections in 20 trials at half the full effect.")
g.legend(svg, 815, 76, [("Clean lines", g.SERIES[0]), ("Remaining lines", g.SERIES[1])])
box = (210, 106, 550, 375)
x, y = g.axes(svg, *box, (-.65, 1.35), (.5, 6.5), "D in full-section word length SDs", "Section and word",
              xfmt=lambda v: f"{v:g}", yfmt=lambda v: " "*22)
svg.line(x(0), 106, x(0), 481, g.INK_SOFT, 1.5)
svg.text(x(0), 95, "Same length", 11, g.INK, "middle")
g.better_hint(svg, *box, "axis", label="longer")
print("| Section | Target | Group | D | Low | High |\n|---|---|---|---:|---:|---:|")
for i, r in enumerate(data):
    name = r[0] + " · " + groups[r[1]]
    j = int(r[2] == "Complement")
    color = g.SERIES[j]
    value, lo, hi = map(float, r[6:9])
    print(f"| {r[0]} | {r[1]} | {r[2]} | {value} | {lo} | {hi} |")
    cy = y(6-i//2)
    if not j:
        svg.text(200, cy+4, name, 12, g.INK, "end")
    cy += 10*(2*j-1)
    svg.line(x(lo), cy, x(hi), cy, color, 2)
    for v in (lo, hi):
        svg.line(x(v), cy-5, x(v), cy+5, color, 2)
    g.marker(svg, "circle", x(value), cy, color, f"{name} · {r[2]} {value:+.3f} [{lo:.3f}, {hi:.3f}]")
    if i == 6:
        g.callout(svg, x(value), cy, f"{value:+.3f}", dx=70, dy=-12)
    else:
        svg.text(max(x(hi), x(0))+10, cy+4, f"{value:+.3f}", 12, g.INK, tabular=True)
height = g.footnote(svg, ["ZL3b-n · IT2a-n · GC2a-n", "t723_clean.py · seeds 663 and 723"], g.host_specs(),
                    ["Bars show 95% whole-page intervals. Clean lines require identical words, with no unreadables or uncertain spaces."],
                    536, "https://github.com/nmoinvaz/voynich-log")
(out / "t723.svg").write_text(svg.finish(height))
