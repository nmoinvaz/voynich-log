"""Graph the 271 ligature marks by stratum kind, committed T851 against the replay."""
import csv
from pathlib import Path

import data_graphs as dg

ROOT = Path(__file__).resolve().parent.parent
KINDS = (("single_page", "word on one page"), ("constant", "several pages, flags all equal"),
         ("mobile", "several pages, both flags"))


def marks(folder):
    with (folder / "coverage.csv").open() as handle:
        return {r["status"]: int(r["marks"]) for r in csv.DictReader(handle)}


old, new = marks(ROOT / "results/t851"), marks(ROOT / "results/t1246/replay")
svg = dg.Svg(760)
top = dg.caption(svg, 24, 24, "T851 replay: only one ligature mark can change pages",
                 "Strata are word × hand × section. Bars: replay. Diamonds: T851. A pair needs two movable marks.")
x, w, h = 230, 490, 40 * len(KINDS)
xmap, _ = dg.axes(svg, x, top, w, h, (0, 250), (0, len(KINDS)), "marked tokens (count)",
                  "stratum kind", yfmt=lambda v: " " * 29)
for k, (status, label) in enumerate(KINDS):
    y = top + 40 * k + 10
    svg.text(x - 10, y + 14, label, size=11, anchor="end", fill=dg.INK)
    svg.add(f'<path d="{dg.bar_path(x, y, xmap(new[status]) - x, 20)}" fill="{dg.SERIES[0]}">'
            f'<title>replay {new[status]}</title></path>')
    dg.marker(svg, "diamond", xmap(old[status]), y + 10, dg.SERIES[1], f"T851 {old[status]}")
    svg.text(xmap(new[status]) + 12, y + 14, "" if status == "mobile" else str(new[status]),
             size=11, fill=dg.INK,
             tabular=True)
    print(f"{status:12} T851 {old[status]:4} replay {new[status]:4}")
dg.callout(svg, xmap(new["mobile"]), top + 40 * 2 + 20, "1 movable mark", dx=40, dy=0)
bottom = top + h + 50
height = dg.footnote(svg, ["t851_gate.py of 25b3f3f4 at 58468603"],
                     dg.host_specs(), [], bottom,
                     repo_url="https://github.com/nmoinvaz/voynich-log")
(ROOT / "results/t1246/marks.svg").write_text(svg.finish(height))
