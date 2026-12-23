"""T791: how much more often q follows each v101 sh shape than it follows ch."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t1188/replay"
s = json.loads((out / "score.json").read_text())
p = {k: v["p"] for k, v in s["tests"].items()}
everyone = 100 * s["control"]["gap"]
names = {"2": "v101 2", "3": "v101 3", "5": "v101 5", "rare": "v101 %, +, ! pooled"}

left, right, top, row, limit = 230, 700, 110, 44, 16
x = lambda v: left + v / limit * (right - left)
bottom = top + row * len(s["classes"])

svg = g.Svg(760)
svg.text(18, 26, "q follows sh more often than ch, and no plume shape stands out", 18, g.INK, weight="bold")
svg.text(18, 50, "Share of next words starting with q, each sh shape minus ch in the same frame (points).")
svg.text(18, 68, f"Shapes against each other: p = {p['A']:.2f} (page and ending), {p['B']:.2f} (word), "
                 f"{p['C']:.2f} (line).")
for v in range(0, limit + 1, 4):
    svg.line(x(v), top, x(v), bottom, g.GRID, 1)
    svg.text(x(v), bottom + 18, f"+{v}" if v else "0", 11, g.INK_SOFT, "middle", tabular=True)
svg.text((left + right) / 2, bottom + 38, "q next, sh minus ch (percentage points)", 12, g.INK_SOFT, "middle")
for i, (name, c) in enumerate(s["classes"].items()):
    gap, y = 100 * c["gap_against_ch"], top + row * i + 10
    svg.text(left - 10, y + 16, f"{names[name]} · {c['units']:,} words", 12, g.INK, "end", tabular=True)
    svg.add(f'<path d="{g.bar_path(left, y, x(gap) - left, 24)}" fill="{g.SERIES[0]}">'
            f'<title>{names[name]}: {gap:+.1f} points</title></path>')
    svg.text(x(gap) - 8, y + 16, f"{gap:+.1f}", 12, "#ffffff", "end", "bold", tabular=True)
svg.line(x(everyone), top - 8, x(everyone), bottom, g.INK, 1.5)
svg.text(x(everyone), top - 14, f"all sh {everyone:+.1f}", 11, g.INK, "middle")
height = g.footnote(svg, ["GC2a-n (v101) · T442b table", "t791_shapes.py · Random(791)"], g.host_specs(),
                    ["Only v101 records the shapes. One less common shape differing alone by 8 points could be missed."],
                    bottom + 52, "https://github.com/nmoinvaz/voynich-log")
(out / "t791.svg").write_text(svg.finish(height))
print("| Shape | Units | q next, against ch (points) |\n|---|---:|---:|")
for name, c in s["classes"].items():
    print(f"| {name} | {c['units']:,} | {100 * c['gap_against_ch']:+.1f} |")
