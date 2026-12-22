"""Show the uncertain-join odds for the pooled initials and for y alone."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t711"
data = [[s.strip() for s in r.split("|")[1:-1]] for r in (out / "tables.md").read_text().splitlines()
        if r.startswith("| ") and r.split("|")[2].strip() in ("y+t", "y") and r.split("|")[3].strip() == "1"]
if len(data) != 4:
    raise ValueError("missing rows")
data.sort(key=lambda r: (r[1] == "y", r[0] == "GC2a"))
svg = g.Svg(855)
svg.text(18, 26, "Uncertain spaces after the first glyph of a word", 18, g.INK, weight="bold")
svg.text(18, 50, "The page-adjusted odds ratios for y alone agree closely. Bars show 95% whole-page intervals.")
g.legend(svg, 815, 76, [("ZL3b", g.SERIES[0]), ("GC2a", g.SERIES[1])])
box = (150, 106, 595, 205)
x, y = g.axes(svg, *box, (0, 5), (.5, 4.5), "Odds ratio for a line opener versus an internal word", "Initial and reading",
              xfmt=lambda v: f"{v:g}", yfmt=lambda v: " "*13)
svg.line(x(1), 106, x(1), 311, g.INK_SOFT, 1.5)
svg.text(x(1), 95, "Equal odds", 11, g.INK, "middle")
g.better_hint(svg, *box, "axis", label="higher odds")
print("| Reading | Initial | OR | Low | High |\n|---|---|---:|---:|---:|")
for i, r in enumerate(data):
    name = r[1].replace("+", " or ") + " · " + r[0]
    color = g.SERIES[int(r[0] == "GC2a")]
    odds, lo, hi = map(float, r[11:14])
    print(f"| {r[0]} | {r[1]} | {odds} | {lo} | {hi} |")
    cy = y(4-i)
    svg.text(140, cy+4, name, 12, g.INK, "end")
    svg.line(x(lo), cy, x(hi), cy, color, 2)
    for v in (lo, hi):
        svg.line(x(v), cy-5, x(v), cy+5, color, 2)
    g.marker(svg, "circle", x(odds), cy, color, f"{name} · {odds:.3f} [{lo:.3f}, {hi:.3f}]")
    if i == 1:
        g.callout(svg, x(odds), cy, f"{odds:.2f}", dx=39, dy=-16)
    else:
        svg.text(x(hi)+10, cy+4, f"{odds:.2f}", 12, g.INK, tabular=True)
height = g.footnote(svg, ["ZL3b and GC2a · native marks", "t711_gaps.py · seeds 711 and 2711"], g.host_specs(),
                    ["Only the pooled rows decide. Just one page per reading informs the separate t comparison."],
                    366, "https://github.com/nmoinvaz/voynich-log")
(out / "t711.svg").write_text(svg.finish(height))
