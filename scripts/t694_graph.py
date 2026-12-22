"""Plot the original echo estimates with the two recovery counts beside them."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t694"


def rows(source):
    return [[s.strip() for s in r.split("|")[1:-1]] for r in
            (out / source).read_text().splitlines() if r.startswith("| ")][2:]


scores = rows("reference.md")[:1] + rows("tables.md")
hits = {r[0]: (r[2].rstrip("\\*"), r[6].rstrip("\\*")) for r in rows("comparison.md")[:21]}
if len(scores) != 22 or len(hits) != 21:
    raise ValueError("missing observations")
svg = g.Svg(855)
svg.text(18, 27, "Vertical echoes in the Voynich and 21 comparison manuscripts", 18, g.INK, weight="bold")
svg.text(18, 49, "Bars show 95% page intervals. The columns count detections out of 20 at a fixed copy rate and a matched peak.")
g.legend(svg, 650, 74, [("ZL", g.SERIES[1]), ("Comparison", g.SERIES[0])])
box = (93, 105, 553, 550)
x, y = g.axes(svg, *box, (-.2, .35), (.5, 22.5), "Peak in the observed-to-expected ratio", "Text",
              xfmt=lambda v: f"{v:.2f}", yfmt=lambda v: " "*9)
for value in (0, .05):
    svg.line(x(value), box[1], x(value), box[1]+box[3], g.INK_SOFT, 1)
svg.text(x(.05), 95, ".05 threshold", 11, g.INK, "middle")
g.better_hint(svg, box[0], box[1]+35, *box[2:], "axis", label="larger peak")
for col, label in zip((709, 792), ("Fixed rate", "Matched")):
    svg.text(col, 94, label, 12, g.INK, "middle", weight="bold")
print("| Text | Peak | Low | High | Fixed | Matched |\n|---|---:|---:|---:|---:|---:|")
for i, record in enumerate(scores):
    name = record[0].split()[0]
    peak = float(record[10])
    lo, hi = map(float, record[11][1:-1].split(","))
    if not -.2 <= lo <= hi <= .35:
        raise ValueError("interval outside axis")
    cy = y(22-i)
    color = g.SERIES[int(name == "ZL")]
    svg.text(82, cy+4, name, 12, g.INK, "end")
    svg.line(x(lo), cy, x(hi), cy, color, 2)
    for v in (lo, hi):
        svg.line(x(v), cy-4, x(v), cy+4, color, 1.5)
    g.marker(svg, "circle", x(peak), cy, color, f"{name} · {peak:.4f} [{lo:.4f}, {hi:.4f}]")
    if name == "ZL":
        g.callout(svg, x(peak), cy, f"{peak:.3f}", dx=80, dy=-6)
    counts = hits.get(name, ("—", "—"))
    for col, n in zip((709, 792), counts):
        bold = n.isnumeric() and int(n) >= 16
        svg.text(col, cy+4, n, 12, g.INK if bold else g.INK_SOFT, "middle",
                 weight="bold" if bold else "normal", tabular=True)
    print(f"| {name} | {peak} | {lo} | {hi} | {counts[0]} | {counts[1]} |")
height = g.footnote(svg, ["T389 item 6 · T652 panel", "t694_echo.py and t694_match.py"], g.host_specs(),
                    ["Bold counts pass. The matched gate was added after scoring began. A positive also requires z ≥ 4."],
                    box[1]+box[3]+54, "https://github.com/nmoinvaz/voynich-log")
(out / "t694.svg").write_text(svg.finish(height))
