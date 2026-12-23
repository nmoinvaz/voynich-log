"""Plot the line contrasts for the primary reading."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t1171/replay"
data = [[s.strip() for s in r.split("|")[1:-1]] for r in (out / "tables.md").read_text().splitlines()
        if r.startswith("| ZL3b-") and " | Main | " in r]
values = {(r[0][-1], r[1], r[4]): tuple(map(float, r[5:8])) for r in data}
if len(values) != 16 or len(data) != len(values):
    raise ValueError("expected four rows per sample")
svg = g.Svg(855)
svg.text(18, 26, "Which part of the word adds length?", 18, g.INK, weight="bold")
svg.text(18, 50, "In B, the core accounts for nearly all the extra length at paragraph ends. Longer endings account for it at line starts.")
g.legend(svg, 815, 76, [("Core", g.SERIES[0]), ("Closing unit", g.SERIES[1])])
box = (216, 105, 540, 282)
x, y = g.axes(svg, *box, (-.2, .8), (.5, 4.5), "Mean excess over other words on the same line (EVA glyphs)",
              "Section and target", xfmt=lambda v: f"{v:.1f}", yfmt=lambda v: " "*22)
svg.line(x(0), 105, x(0), 387, g.INK_SOFT, 1.5)
svg.text(x(0), 93, "No excess", 11, g.INK, "middle")
g.better_hint(svg, *box, "axis", label="longer")
print("| Section | Target | Part | Excess | Low | High |\n|---|---|---|---:|---:|---:|")
for i, (section, target) in enumerate([("A", "Final"), ("A", "First"), ("B", "Final"), ("B", "First")]):
    name = section + (" · Paragraph end" if target == "Final" else " · Line start")
    svg.text(206, y(4-i)+4, name, 12, g.INK, "end")
    for j, part in enumerate(("Core", "Closer")):
        value, lo, hi = values[section, target, part]
        print(f"| {section} | {target} | {part} | {value} | {lo} | {hi} |")
        cy, color = y(4-i) + 11*(2*j-1), g.SERIES[j]
        svg.line(x(lo), cy, x(hi), cy, color, 2)
        for v in (lo, hi):
            svg.line(x(v), cy-5, x(v), cy+5, color, 2)
        g.marker(svg, "circle", x(value), cy, color, f"{name} · {part} {value:+.3f} [{lo:.3f}, {hi:.3f}]")
        if i == 3 and j == 1:
            g.callout(svg, x(value), cy, f"{value:+.3f}", dx=105, dy=-12)
        else:
            svg.text(x(hi)+10, cy+4, f"{value:+.3f}", 12, g.INK, tabular=True)
height = g.footnote(svg, ["ZL3b-n · T419b closing units", "t715_parts.py · seed 715"], g.host_specs(),
                    ["Bars span 95% of page draws. The first glyph always counts as one. Line starts use continuing lines only."],
                    443, "https://github.com/nmoinvaz/voynich-log")
(out / "t715.svg").write_text(svg.finish(height))
