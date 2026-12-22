"""Plot powered pairs for each copying panel and the ZL reference."""
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t698"
old = (out.parent / "t665/plan.md").read_text().split("## Gate results")[1]
strong = {r.split("|")[1].strip(): int(r.split("|")[-3]) for r in old.splitlines() if r.endswith(" pass |")}
zl = (out.parent / "t658/tables.md").read_text()
strong["ZL3b"] = int(re.search(r"At least 16/20 for (\d+) pairs", zl)[1])
weak = {r.split("[")[1].split("]")[0]: int(r.split("|")[-3])
        for r in (out / "gate.md").read_text().splitlines() if r.startswith("| [")}
if len(weak) != 11 or set(weak) != set(strong):
    raise ValueError("panel mismatch")

svg = g.Svg(855)
svg.text(18, 26, "Which manuscripts can detect weaker pairs of line openings?", 18, g.INK, weight="bold")
svg.text(18, 48, "Each point counts pairs detected in at least 16 of 20 trials. A manuscript needs 16 such pairs.")
g.legend(svg, 825, 75, [("1.33 × expected", g.SERIES[0]), ("1.70 × expected", g.SERIES[-1])])
box = (98, 104, 678, 341)
x, y = g.axes(svg, *box, (0, 125), (.5, 11.5), "Number of pairs meeting the detection rule", "Text",
              xfmt=lambda v: f"{v:g}", yfmt=lambda v: " "*12)
svg.line(x(16), box[1], x(16), box[1]+box[3], g.INK_SOFT, 1.5)
svg.text(x(16), 94, "16 required", 11, g.INK, "middle")
g.better_hint(svg, *box, "axis", label="more pairs")
print("| Text | 1.33 × | 1.70 × |\n|---|---:|---:|")
for i, (key, n) in enumerate(weak.items()):
    cy = y(11-i)
    print(f"| {key} | {n} | {strong[key]} |")
    svg.text(85, cy+4, key, 12, g.INK, "end")
    svg.line(x(n), cy, x(strong[key]), cy, g.SERIES[-1])
    for value, tag, color, shape in [(n, "1.33", g.SERIES[0], "circle"),
                                     (strong[key], "1.70", g.SERIES[-1], "square")]:
        g.marker(svg, shape, x(value), cy, color, f"{key} · {tag} × · {value} pairs")
    if key == "ZL3b":
        g.callout(svg, x(n), cy, str(n), dx=31, dy=-10)
    else:
        svg.text(x(n)+8, cy-5, str(n), 11, g.INK, weight="bold", tabular=True)
    svg.text(x(strong[key])+10, cy+4, str(strong[key]), 11, g.INK, tabular=True)
height = g.footnote(svg, ["T665 and T658 · stronger plants", "t698_pairs.py · seed 658"], g.host_specs(),
                    ["ZL3b is a reference. Each manuscript has a different set of eligible pairs."],
                    box[1]+box[3]+55, "https://github.com/nmoinvaz/voynich-log")
(out / "t698.svg").write_text(svg.finish(height))
