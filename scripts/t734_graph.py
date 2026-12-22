"""Compare GC and ZL on the same page deletions."""
from math import ceil
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

root = Path(__file__).resolve().parents[1] / "results/t734"


def read(path, heading):
    text = (root / path).read_text().split("## "+heading+"\n")[1].strip()
    for line in text.split("\n\n")[0].splitlines()[2:]:
        yield [item.strip() for item in line.split("|")[1:-1]]


results = {(s, k): tuple(map(float, vals)) for s, k, *vals in read("tables.md", "Paired jackknife")}
zl = {s: float(vals[1]) for s, k, *vals in read("control.md", "Original ending link") if k == "ZL"}
limit = ceil(max(abs(d)+e for _, _, _, d, e, _ in results.values())*1.08/.005)*.005
svg = g.Svg(932)
svg.text(16, 26, "GC ending link relative to ZL after joining uncertain spaces", 17, g.INK, weight="bold")
svg.text(16, 47, "The dots are differences in the ten-seed mean ratio. Each bar extends one paired jackknife standard error on either side.")
g.legend(svg, 908, 72, [("A", g.SERIES[0]), ("B", g.SERIES[1])])
labels = [("original", "Original GC"), ("only", "GC-only divisions"), ("all", "All uncertain gaps")]
x0, y0, width, height = 206, 106, 514, 6*40
x, y = g.axes(svg, x0, y0, width, height, (-limit, limit), (.5, 6.5),
              "Difference in T369 ratio R (GC − ZL)", "Reading",
              xfmt=lambda v: f"{v:+.3f}" if abs(v) > 1e-8 else "0", yfmt=lambda v: " "*23)
svg.line(x(0), y0, x(0), y0+height, g.INK_SOFT, 1.3)
svg.text(x(0), y0-9, "ZL", 11, g.INK, "middle")
cut = x(.062-zl["A"])
svg.line(cut, y0, cut, y(3.5), g.WARN, 1.5)
svg.text(cut, y0-9, "A cutoff", 11, g.INK, "middle")
svg.text(800, y0-9, "GC R", 11, g.INK, "end", "bold")
svg.text(910, y0-9, "Distance (SE)", 11, g.INK, "end", "bold")
svg.line(50, y(3.5), 910, y(3.5), g.INK_SOFT)
for j, sec in enumerate("AB"):
    color = g.SERIES[j]
    for i, (key, label) in enumerate(labels):
        _, ratio, _, d, e, z = results[sec, key]
        if abs(ratio-zl[sec]-d) > .000002:
            raise ValueError("contrast mismatch")
        cy = y(6-i-j*3)
        svg.text(55, cy+4, sec, 12, color, "start", "bold")
        svg.text(196, cy+4, label, 11, g.INK, "end")
        svg.line(x(d-e), cy, x(d+e), cy, color, 2)
        for a in (d-e, d+e):
            svg.line(x(a), cy-3, x(a), cy+3, color)
        g.marker(svg, "circle", x(d), cy, color, f"{sec} · {label} · {d:+.6f} ± {e:.6f}")
        svg.text(800, cy+4, f"{ratio:.4f}", 11, g.INK, "end", tabular=True)
        svg.text(910, cy+4, f"{z:+.2f}", 11, g.INK, "end", tabular=True)
h = g.footnote(svg, ["T646 page blocks", "t734_joined.py"], g.host_specs(),
               ["Only A with all uncertain gaps joined decides. Its ratio must be below 0.062 and within one paired SE of ZL."],
               y0+height+56, "https://github.com/nmoinvaz/voynich-log")
(root / "t734.svg").write_text(svg.finish(h))
