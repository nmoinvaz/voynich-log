"""Draw the T989 cumulative change in CPU time, baseline against the final solver, per benchmark case.
Usage: t989_graph.py OUTDIR TIMES_CSV [LABEL] [TIMES_CSV LABEL ...]   (each CSV from t989_bench.py time, old = baseline)"""
import csv, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import data_graphs as dg  # noqa: E402

out = Path(sys.argv[1]); args = sys.argv[2:]
series = []
for i in range(0, len(args), 2):
    rows = list(csv.DictReader(open(args[i])))
    ch = {}
    for c in dict.fromkeys(r["case"] for r in rows):
        o = statistics.median(float(r["old_s"]) for r in rows if r["case"] == c)
        n = statistics.median(float(r["new_s"]) for r in rows if r["case"] == c)
        ch[c] = (100 * (n - o) / o, o, n)
    series.append((args[i + 1] if i + 1 < len(args) else "macmini", ch))
cases = ["p1a", "p1b", "p2", "p3"]
W, x, y, w, gh = 720, 120, 56, 520, 52
h = gh * len(cases)
svg = dg.Svg(W)
dg.caption(svg, 16, 22, "Rust solver: CPU time, baseline against final build", "Median of 9 paired runs per case, nice 10; all outputs byte-identical to the baseline")
lo = -50
xm, ym = dg.axes(svg, x, y, w, h, (lo, 0), (0, len(cases)), "change in CPU time against baseline (%)", "benchmark case", xfmt=lambda v: f"{v:+.0f}%", yfmt=lambda v: " " * 6)
px10 = xm(-10)
svg.line(px10, y, px10, y + h, dg.INK_SOFT)
svg.text(px10, y - 6, "-10% bar", size=10, anchor="middle")
bh = 16 if len(series) == 1 else 12
for i, c in enumerate(cases):
    gy = y + i * gh
    svg.text(x - 8, gy + gh / 2 + 4, c, size=11, fill=dg.INK, anchor="end")
    for k, (name, ch) in enumerate(series):
        v, o, n = ch[c]; by = gy + 8 + k * (bh + 3)
        svg.add(f'<path d="{dg.bar_path(xm(v), by, xm(0) - xm(v), bh)}" fill="{dg.SERIES[k]}"><title>{name} {c}: {o:.3f} s to {n:.3f} s, {v:+.1f}%</title></path>')
        svg.text(xm(v) - 5, by + bh - 3, f"{v:+.1f}%", size=10, anchor="end", tabular=True)
dg.better_hint(svg, x, y, w, h, "axis", label="faster", reverse=True)
if len(series) > 1: dg.legend(svg, x + w, y - 14, [(n, dg.SERIES[k]) for k, (n, _) in enumerate(series)])
height = dg.footnote(svg, ["solver/ at 0b195a45 against 71c3a35b"], dg.host_specs(), [], y + h + 36, "github.com/nmoinvaz/voynich-log")
(out / "t989.svg").write_text(svg.finish(height))
for name, ch in series:
    for c in cases: print(f"{name:10} {c:4} {ch[c][1]:.3f} s -> {ch[c][2]:.3f} s  {ch[c][0]:+.1f}%")
