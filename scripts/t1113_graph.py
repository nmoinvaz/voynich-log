"""T1113: T819's gate detections out of 20, as replayed."""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t1113"
rows = [r for r in csv.DictReader(open(out / "replay/t819.csv")) if r["part"] != "any"]
series = [("binomial plant", g.SERIES[0], "circle", "binomial"),
          ("weak plant, 30% (control)", g.SERIES[1], "triangle", "weak30"),
          ("fixed plant", g.SERIES[-1], "square", "fixed819")]

svg = g.Svg(760)
svg.text(18, 26, "With a binomial plant, only F757's gate falls under its bar", 17, g.INK, weight="bold")
svg.text(18, 48, "Gate detections in 20 planted draws, seed 819. A dash marks each gate's bar; IT2a under F857 "
                 "has none.")
svg.text(18, 66, "The replay equals T819 in every run.")
left, top, width, height = 66, 112, 660, 300
xmap, ymap = g.axes(svg, left, top, width, height, (0, len(rows)), (0, 23), "reading, grouped by finding",
                    "draws detected (of 20)", xfmt=lambda v: "", yfmt=lambda v: f"{v:.0f}" if v <= 20 else "")
for v in xmap.ticks()[1:]:
    svg.line(xmap(v), top, xmap(v), top + height - 1, g.SURFACE, 2)
findings = [r["finding"] for r in rows]
for finding in dict.fromkeys(findings):
    first, count = findings.index(finding), findings.count(finding)
    svg.text(xmap(first + count / 2), top + 13, finding, size=12, fill=g.INK, anchor="middle", weight="bold")
    if first:
        svg.line(xmap(first), top, xmap(first), top + height, g.GRID, 2)
points = {i: {k: (xmap(k + .5), ymap(int(r[column]))) for k, r in enumerate(rows)}
          for i, (_, _, _, column) in enumerate(series)}
for k, r in enumerate(rows):
    need = 20 if r["finding"] == "F732" else 18 if r["finding"] in ("F757", "F763") else 16
    if r["bar_met"] != "beside":
        svg.line(xmap(k + .14), ymap(need), xmap(k + .86), ymap(need), g.INK, 2)
    label = " ".join(filter(None, (r["reading"], "" if r["finding"] == "F732" else r["part"])))
    svg.text(xmap(k + .5), top + height + 15, label, size=10, anchor="middle")
spread = g.dodge_markers(points, step=12.0, tol=9.0)
for i, (name, color, shape, column) in enumerate(series):
    for k, (x, y) in spread[i].items():
        r = rows[k]
        g.marker(svg, shape, x, y, color, f"{r['finding']} {r['reading']} {r['part']}, {name}: {r[column]} of 20")
k = next(k for k, r in enumerate(rows) if r["finding"] == "F757" and r["reading"] == "GC2a")
g.callout(svg, *spread[0][k], "F757: 10, 13 and 5 of 20", 40, 34)
g.better_hint(svg, left, top, width, height, "right", label="more detected")
g.legend(svg, left + width, 94, [(name, color) for name, color, _, _ in series])
bottom = g.footnote(svg, ["ZL3b, IT2a, GC2a", "t819_gate.py replayed by t1113_run.sh", "Python 3.14"],
                    g.host_specs(), [],
                    top + height + 40, "https://github.com/nmoinvaz/voynich-log")
(out / "t1113.svg").write_text(svg.finish(bottom))
print("| Finding | Reading | Part | Binomial | Weak | Fixed |\n|---|---|---|---:|---:|---:|")
for r in rows:
    print(f"| {r['finding']} | {r['reading']} | {r['part']} | {r['binomial']} | {r['weak30']} | {r['fixed819']} |")
