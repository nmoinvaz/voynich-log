"""Show positive evidence and missing coverage by edition."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t748"
rows = (out / "tables.md").read_text().split("## Editions")[1].split("## Interlinear")[0]
counts = {}
for line in rows.splitlines():
    fields = [s.strip() for s in line.split("|")[1:-1]]
    if fields and fields[1].isdigit() and fields[0] != "Pre-GC":
        counts[fields[0]] = tuple(map(int, fields[1:3]))
dates = {line.split("|")[1].strip(): line.split("|")[2].strip()
         for line in (out / "sources.md").read_text().splitlines() if line.startswith("| ") and "](" in line}
if list(counts) != list(dates):
    raise ValueError("edition order")
svg = g.Svg(855)
svg.text(18, 26, "Which earlier editions carry the 261 shared marks?", 18, g.INK, weight="bold")
svg.text(18, 49, "The 1998 files combine several readers. All public ZL editions in this audit postdate Claston.")
colors = (g.SERIES[0], g.SERIES[1], g.GRID)
g.legend(svg, 822, 78, list(zip(("Comma", "Matched without comma", "Unresolved"), colors)))
box = (179, 95, 557, 377)
x, y = g.axes(svg, *box, (0, 261), (0, 10), "Shared ZL and GC marks (count)", "Edition",
              xfmt=lambda v: f"{v:.0f}", yfmt=lambda v: " "*18)
svg.text(793, 96, "Commas", 11, g.INK, "middle")
print("| Edition | Commas | Matched without comma | Unresolved |\n|---|---:|---:|---:|")
for i, (key, (yes, known)) in enumerate(counts.items()):
    label = ("EVA " if i < 4 else "ZL ")+key+" · "+dates[key]
    h = y(9.45-i-(.85 if i >= 4 else 0))
    svg.text(168, h+4, label, 12, g.INK, "end", tabular=True)
    for a, b, color in zip((0, yes, known), (yes, known, 261), colors):
        if a < b:
            svg.line(x(a), h, x(b), h, color, 16)
    svg.text(793, h+4, str(yes), 12, g.INK, "middle", tabular=True)
    print(f"| {key} | {yes} | {known-yes} | {261-known} |")
    if key == "E6":
        g.callout(svg, x(yes), h, "9 shared marks in 1998", dx=34, dy=29)
        svg.text(735, h+33, "Original LZ unavailable", 11, g.INK_SOFT, "end")
height = g.footnote(svg, ["T748 · sources.md", "t748_marks.py"], g.host_specs(),
                    ["Counts apply to the T744 sample. A missing match gives no evidence about the original boundary."],
                    526, "https://github.com/nmoinvaz/voynich-log")
(out / "t748.svg").write_text(svg.finish(height))
