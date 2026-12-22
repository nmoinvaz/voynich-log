"""Plot the later-line opening share for each tested glyph and hand."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

root = Path(__file__).resolve().parents[1] / "results/t685"
data = {}
for line in (root / "tables.md").read_text().split("## Verdicts")[0].splitlines():
    if not line.startswith("| ZL3b |"):
        continue
    _, hand, glyph, lines, opens, tokens, share, _, expected, _, _, eligible = [
        v.strip() for v in line.split("|")[1:-1]]
    if int(tokens):
        data[glyph, hand] = float(share[:-1]), float(expected[:-1]), eligible, opens, tokens
if len(data) != 12:
    raise ValueError("missing ZL rows")

svg = g.Svg(855)
svg.text(18, 26, "Later lines favor y and t openings and avoid ch across hands", 17, g.INK, weight="bold")
svg.text(18, 49, "Each row tracks words with the specified initial. Hand 4 has no eligible lines. Asterisks mark low power.")
g.legend(svg, 817, 74, [("ZL3b", g.SERIES[0]), ("Within-line expectation", g.SERIES[-1])])
box = (133, 91, 617, 456)
x, y = g.axes(svg, *box, (0, 55), (.5, 12.5), "Share of words with this initial that open a later line (%)",
              "Initial and hand", xfmt=lambda a: f"{a:g}", yfmt=lambda a: " "*14)
g.better_hint(svg, *box, "axis", label="more starts")
print("| Glyph | Hand | Opens | Words | Share | Expected | Testable |\n|---|---|---:|---:|---:|---:|---|")
for i, (glyph, hand) in enumerate((k, h) for k in ("y", "t", "ch") for h in "1235"):
    obs, expected, eligible, count, total = data[glyph, hand]
    suffix = "*" if eligible == "no" else ""
    cy = y(12-i)
    if i in (4, 8):
        svg.line(54, cy-19, x(55), cy-19, g.GRID, 2)
    label = f"{glyph} · Hand {hand}{suffix}"
    svg.text(122, cy+4, label, 12, g.INK, "end")
    svg.line(x(expected), cy, x(obs), cy, g.INK_SOFT, 1)
    for v, color in [(expected, g.SERIES[-1]), (obs, g.SERIES[0])]:
        g.marker(svg, "circle", x(v), cy, color, f"{label} · {v:.4f}%")
    if i == 2:
        g.callout(svg, x(obs), cy, f"{count}/{total}", dx=20, dy=-13)
    else:
        svg.text(x(obs)+10, cy-6 if obs < expected else cy+4, f"{obs:.1f}%", 11, g.INK, tabular=True)
    print(f"| {glyph} | {hand} | {count} | {total} | {obs:.4f}% | {expected:.4f}% | {eligible} |")
height = g.footnote(svg, ["ZL3b-n · T632 and T668 loaders", "t685_shares.py · exact expectation"], g.host_specs(),
                    ["Hand 5 y just met the power requirement. Its t and ch estimates are descriptive."],
                    604, "https://github.com/nmoinvaz/voynich-log")
(root / "t685.svg").write_text(svg.finish(height))
