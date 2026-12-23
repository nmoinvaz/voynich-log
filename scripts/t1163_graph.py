"""Draw the replayed y-opening hit shares against their mid-line references. Run after t1163_run.sh."""
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/t1163"


def read(name):
    text = (OUT / "replay" / name).read_text()
    return [(100 * float(a), 100 * float(b))
            for a, b in re.findall(r"ch hit shares ([\d.]+) and ([\d.]+),", text)]


rows = []
for plant, name in ((0, "drop_plant.md"), (30, "t631.md")):
    rows += [(f"{reading}, {plant}% plant", *pair) for reading, pair in zip(("ZL3b", "IT2a"), read(name), strict=True)]
rows.sort(key=lambda r: r[0].split(",")[0], reverse=True)

W, x, y, w, row = 760, 150, 84, 500, 34
h = row * len(rows)
svg = dg.Svg(W)
dg.caption(svg, 16, 22, "T631 replay: the planted form still fails",
           "A pass needs the opening share above the reference; 30% of ch openings rewritten as y")
xm, _ = dg.axes(svg, x, y, w, h, (0, 60), (0, len(rows)), "y-words whose remainder follows ch mid-line (%)",
                "reading and plant", xfmt=lambda v: f"{v:g}%", yfmt=lambda v: " " * 18)
print(f"{'run':16} {'opening':>8} {'reference':>10}")
for i, (label, share, reference) in enumerate(rows):
    gy = y + i * row + row / 2
    svg.text(x - 8, gy + 4, label, size=11, fill=dg.INK, anchor="end")
    svg.line(xm(share), gy, xm(reference), gy, dg.GRID, 2)
    dg.marker(svg, "circle", xm(share), gy, dg.SERIES[0], f"{label}, opening share {share:.2f}%")
    dg.marker(svg, "diamond", xm(reference), gy, dg.SERIES[1], f"{label}, reference {reference:.2f}%")
    svg.text(xm(share) - 10, gy + 4, f"{share:.1f}%", size=10, anchor="end", tabular=True)
    svg.text(xm(reference) + 10, gy + 4, f"{reference:.1f}%", size=10, tabular=True)
    print(f"{label:16} {share:7.2f}% {reference:9.2f}%")
share, reference = next((a, b) for label, a, b in rows if label == "ZL3b, 30% plant")
gy = y + [r[0] for r in rows].index("ZL3b, 30% plant") * row + row / 2
dg.callout(svg, xm(share), gy, f"{reference - share:.1f} points short", dx=44, dy=-14)
dg.better_hint(svg, x, y, w, h, "axis", label="to pass")
dg.legend(svg, x + w, y - 20, [("opening y-words", dg.SERIES[0]), ("mid-line reference (diamond)", dg.SERIES[1])])
height = dg.footnote(svg, ["scripts/t631_forms.py on origin/main 4f2cc63d, Python 3.14.10"], dg.host_specs(), [],
                     y + h + 36, "github.com/nmoinvaz/voynich-log")
(OUT / "shares.svg").write_text(svg.finish(height))
