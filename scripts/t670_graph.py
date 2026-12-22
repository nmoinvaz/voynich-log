"""Audit the paired control intervals and plot the count of detections."""
from pathlib import Path
from math import isclose
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

root = Path(__file__).resolve().parents[1] / "results/t670"
text = (root / "tables.md").read_text()


def rows(title):
    body = text.split("## " + title)[1].split("##")[0]
    lines = [s for s in body.splitlines() if s.startswith("|")]
    return [[v.strip() for v in s.split("|")[1:-1]] for s in lines[2:]]


samples = rows("Shuffle and plant checks")
trials = rows("Planted page intervals")
if len(samples) != 6 or len(trials) != 120:
    raise ValueError("missing controls")
svg = g.Svg(855)
svg.text(18, 26, "No sample reliably detected the planted shortening", 17, g.INK, weight="bold")
svg.text(18, 47, "Each word-count match was tested with 0.3 SD shorter last words on one side at a time.")
g.legend(svg, 826, 74, [("Continuing lines", g.SERIES[0]), ("Paragraph ends", g.SERIES[1])])
box = (149, 99, 601, 300)
x, y = g.axes(svg, *box, (0, 20), (.5, 6.5), "Page intervals excluding zero in the expected direction (out of 20)",
              "Reading and filter", xfmt=lambda a: f"{a:g}", yfmt=lambda a: " "*15)
g.better_hint(svg, *box, "axis", label="more hits")
svg.line(x(18), box[1], x(18), box[1]+box[3], g.INK_SOFT, 1.5)
svg.text(x(18), 92, "18 required", 11, g.INK, "middle")
print("| Sample | Continuing | Final |\n|---|---:|---:|")
for i, (tag, *vals) in enumerate(samples):
    selected = [r for r in trials if r[0] == tag]
    if [int(r[1]) for r in selected] != list(range(1, 21)):
        raise ValueError("trial numbering changed")
    for _, _, _, a, b, c, d in selected:
        if not all(isclose(float(v)-float(u), .6, abs_tol=2e-6) for u, v in ((a,c), (b,d))):
            raise ValueError("mirrored intervals differ")
    hits = [sum(float(r[4]) < 0 for r in selected), sum(float(r[5]) > 0 for r in selected)]
    if "--mutate=hits" in sys.argv:
        hits[0] += 1
    if hits != list(map(int, vals[-2:])):
        raise ValueError("hit counts differ from interval table")
    print(f"| {tag} | {hits[0]} | {hits[1]} |")
    label = tag.split("-")[0] + (" filtered" if tag.endswith("filter") else " unfiltered")
    cy = y(6-i)
    svg.text(140, cy+4, label, 12, g.INK, "end")
    for j, n in enumerate(hits):
        yy = cy+8*(2*j-1)
        svg.line(x(0), yy, x(n), yy, g.SERIES[j], 2)
        g.marker(svg, "circle", x(n), yy, g.SERIES[j], f"{tag} · {n}/20")
        if i == j == 0:
            g.callout(svg, x(n), yy, str(n), dx=19, dy=-9)
        else:
            svg.text(x(n)+11, yy+4, str(n), 11, g.INK, tabular=True)
height = g.footnote(svg, ["ZL3b, IT2a and GC2a", "t670_match.py · Random(670)"], g.host_specs(),
                    ["Control data only. No observed contrasts were measured."], 451,
                    "https://github.com/nmoinvaz/voynich-log")
(root / "t670.svg").write_text(svg.finish(height))
