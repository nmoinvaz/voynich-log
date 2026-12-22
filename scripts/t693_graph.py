"""Display the ZL contrasts by paragraph role, including descriptive rows."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

root = Path(__file__).resolve().parents[1] / "results/t693"
report = (root / "tables.md").read_text()
data = {}
for j, label in enumerate(("Continuing lines", "Paragraph ends")):
    for line in report.split("## " + label)[1].split("##")[0].splitlines():
        if line.startswith("| ZL3b"):
            name, hand, gate, pages, count, avg, lo, hi, _, _ = [s.strip() for s in line.split("|")[1:-1]]
            data[hand, j] = (gate, count, float(avg), float(lo), float(hi))
if len(data) != 8:
    raise ValueError("incomplete ZL comparison")

svg = g.Svg(890)
svg.text(16, 26, "Hands 2 and 3 end continuing lines with shorter words", 17, g.INK, weight="bold")
svg.text(16, 47, "Dots show mean D in ZL. Bars give 95% intervals from 2,000 whole-page bootstrap draws.")
g.legend(svg, 868, 72, [("Continuing line", g.SERIES[0]), ("Paragraph end", g.SERIES[1])])
x0, y0, width, height = 145, 104, 612, 4*64
x, y = g.axes(svg, x0, y0, width, height, (-1., .8), (.5, 4.5),
              "Final length minus the mean of the other lengths (text SDs)", "Assigned hand",
              xfmt=lambda v: f"{v:+.1f}" if abs(v) > 1e-8 else "0", yfmt=lambda v: " "*14)
svg.line(x(0), y0, x(0), y0+height, g.INK_SOFT, 1.3)
svg.text(x(0), y0-8, "Equal length", 10, g.INK, "middle")
svg.text(855, y0-8, "Mean D", 11, g.INK, "end", "bold")
svg.line(55, y(2.5), 855, y(2.5), g.INK_SOFT)
for i, hand in enumerate("2351"):
    center = y(4-i)
    svg.text(x0-9, center-2, f"Hand {hand}", 12, g.INK, "end", "bold")
    gate = data[hand, 0][0]
    role = "A comparison" if hand == "1" else "Deciding" if gate == "pass" else "Underpowered"
    svg.text(x0-9, center+13, role, 11, g.INK_SOFT, "end")
    for j, dy in enumerate((-10, 10)):
        cy, color = center+dy, g.SERIES[j]
        _, count, avg, lo, hi = data[hand, j]
        svg.text(855, cy+4, f"{avg:+.4f}", 11, g.INK, "end", tabular=True)
        svg.line(x(lo), cy, x(hi), cy, color, 2)
        for endpoint in (lo, hi):
            svg.line(x(endpoint), cy-3, x(endpoint), cy+3, color)
        g.marker(svg, "circle", x(avg), cy, color, f"{count} lines · {avg:+.6f} ({lo:+.6f} to {hi:+.6f})")
h = g.footnote(svg, ["ZL3b-n", "t693_hands.py · seed 663"], g.host_specs(),
               ["Only continuing lines of hands 2 and 3 decide. All paragraph ends are descriptive."],
               y0+height+56, "https://github.com/nmoinvaz/voynich-log")
(root / "t693.svg").write_text(svg.finish(h))
