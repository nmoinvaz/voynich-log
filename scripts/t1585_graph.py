"""T1585 graph: the 25 batch bars of each cell against its 1,000-draw bar.
Usage: t1585_graph.py OUT_DIR"""
import csv, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_graphs import INK, SERIES, SURFACE, Svg, axes, better_arrow, callout, caption, esc, footnote, host_specs, marker

OUT = Path(sys.argv[1])
VARIANTS = ("V0", "V1", "V2", "V3", "V4")
READINGS = (("ZL3b", 70), ("IT2a", 535))
RANGES = {"B": (90, 140), "A": (30, 75), "pooled": (140, 210)}
TITLE = {"B": "Currier B", "A": "Currier A", "pooled": "A and B pooled"}
DOT, XCOL = SERIES[0], SERIES[1]


def table(name):
    with open(OUT / name, newline="") as f: return list(csv.DictReader(f))


cells = {(r["variant"], r["reading"], r["cell"]): r for r in table("cells.csv")}
bars = {}
for r in table("batches.csv"):
    bars.setdefault((r["variant"], r["reading"], r["cell"]), []).append(float(r["bar"]))

svg = Svg(960)
svg.text(16, 24, "T790's bar from 20 shuffles moves between batches", size=15, fill=INK, weight="bold")
svg.text(16, 42, "Repeated three-word windows across pages. Each cell: 25 batch bars, the 1,000-draw bar and the observed count X.", size=11)
for label, x, kind in (("batch bar (20 draws)", 16, "dot"), ("1,000-draw bar", 170, "line"), ("observed X", 300, "x")):
    if kind == "dot": svg.add(f'<circle cx="{x + 5}" cy="60" r="3.5" fill="{DOT}"/>')
    elif kind == "line": svg.line(x + 5, 52, x + 5, 68, INK, 3)
    else: marker(svg, "diamond", x + 5, 60, XCOL, "observed X")
    svg.text(x + 16, 64, label, size=11, fill=INK)

top = 82
for cell, (lo, hi) in RANGES.items():
    for reading, left in READINGS:
        y = caption(svg, left - 30, top + 12, f"{reading} · {TITLE[cell]}", "Rows are T813's layouts V0 to V4.") - 8
        xmap, ymap = axes(svg, left, y, 370, 150, (lo, hi), (-.5, 4.5), "windows on two or more pages (count)", "layout",
                          yfmt=lambda v: VARIANTS[4 - int(v)])
        for i, v in enumerate(VARIANTS):
            r, row = cells[v, reading, cell], ymap(4 - i)
            for n, b in enumerate(bars[v, reading, cell]):
                svg.add(f'<circle cx="{xmap(b):.1f}" cy="{row + (n % 5 - 2) * 3:.1f}" r="2.8" fill="{DOT}" fill-opacity="0.75">'
                        f'<title>{esc(f"{reading} {v} {cell} batch {n + 1}: {b}")}</title></circle>')
            long = xmap(float(r["long95"]))
            svg.line(long, row - 12, long, row + 12, SURFACE, 6); svg.line(long, row - 12, long, row + 12, INK, 3)
            marker(svg, "diamond", xmap(int(r["X"])), row, XCOL,
                   f"{reading} {v} {cell}: X {r['X']}, long bar {r['long95']}, wins {r['wins']} of 25")
        if cell == "B" and reading == "ZL3b":
            r = cells["V1", reading, cell]
            callout(svg, xmap(int(r["X"])), ymap(3), f"V1: above all {r['wins']} batches", dx=34, dy=-22)
    top += 236
better_arrow(svg, 420, 62, 500, 62, label="stricter")
height = footnote(svg, ["scripts/t1585_recount.py", "T790 null (scripts/t790_phrase.py)", "ZL3b-n, IT2a-n"], host_specs(), [],
                  top + 4, "https://github.com/nmoinvaz/voynich-log")
(OUT / "spread.svg").write_text(svg.finish(height))
for k, r in cells.items():
    print(*k, "X", r["X"], "long", r["long95"], "batch", r["batch05"], r["batch50"], r["batch95"], "wins", r["wins"])
