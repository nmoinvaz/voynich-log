"""Loop accuracy per T607 variant, with the as-is and Naibbe values marked. Usage: t607_graph.py RESULTS_DIR (results/t607)"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402

VARS = [("t580", "as is"), ("no_lift", "no inner lift"), ("no_runon", "no run-on"), ("no_cap", "no cap, no run-on"),
        ("six_tables", "six tables"), ("chart_off", "chart off"), ("three_tables", "three tables")]
out = Path(sys.argv[1])


def finals(name):
    by = {}
    for ln in (out / name).read_text().splitlines():
        r = json.loads(ln); by[r["run"], r["round"]] = r
    return {run: r for (run, _), r in by.items() if r["final"]}


main, ctl = finals("main.jsonl"), finals("control.jsonl")
loop = {v: [main[f"{v}_mdl_s{s}"]["acc"] for s in range(3)] for v, _ in VARS}
ceil = {v: statistics.median(main[f"{v}_ceil_s{s}"]["acc"] for s in range(3)) for v, _ in VARS}
asis, naibbe = statistics.median(loop["t580"]), ctl["ctl_naibbe"]["acc"]

W, X0, Y0, PW, PH = 1080, 80, 120, 680, 320
svg = dg.Svg(W)
dg.caption(svg, 60, 24, "Removing one habit of the scribe does not make T580 readable blind",
           "Final accuracy of the re-splitting loop from the mdl start, Genesis Latin, B layout, seed 900. One dot per seed, bar is the median. The no-cap ceiling is solver-limited (t607.md).")
dg.legend(svg, W - 40, 80, [("loop final, one seed", dg.SERIES[0]), ("true-start ceiling, median", dg.SERIES[9])])
X, Y = dg.axes(svg, X0, Y0, PW, PH, (.5, 7.5), (0, 1), "scribe variant", "accuracy after the loop (share of letters)",
               xfmt=lambda v: "", yfmt=lambda v: f"{v:.1f}")
for ref, label, color in ((naibbe, f"Naibbe {naibbe:.3f}", dg.SERIES[2]), (asis, f"as is {asis:.3f}", dg.SERIES[1])):
    svg.add(f'<line x1="{X0}" y1="{Y(ref):.1f}" x2="{X0 + PW}" y2="{Y(ref):.1f}" stroke="{color}" stroke-width="1.5" stroke-dasharray="6 4"/>')
    svg.text(X0 + PW + 40, Y(ref) + 4, label, size=11, fill=dg.INK, weight="bold")
for ref, label in ((.60, "favored at .60"), (.25, "refuted at .25")):
    svg.add(f'<line x1="{X0}" y1="{Y(ref):.1f}" x2="{X0 + PW}" y2="{Y(ref):.1f}" stroke="{dg.INK_SOFT}" stroke-width="1" stroke-dasharray="2 4"/>')
    svg.text(X0 + PW + 40, Y(ref) + 4, label, size=10)
for i, (v, label) in enumerate(VARS):
    cx = X(i + 1)
    svg.text(cx, Y0 + PH + 15, label, size=10, fill=dg.INK, anchor="middle")
    med = statistics.median(loop[v])
    svg.line(cx - 22, Y(med), cx + 22, Y(med), dg.INK, 2)
    dg.marker(svg, "diamond", cx + 32, Y(ceil[v]), dg.SERIES[9], f"{label}: true-start ceiling median {ceil[v]:.3f}")
    for k, a in enumerate(loop[v]):
        dg.marker(svg, "circle", cx + (k - 1) * 12 - 6, Y(a), dg.SERIES[0], f"{label}, seed {k}: loop final {a:.3f}")
    print(f"{label:20s} loop {' '.join(f'{a:.3f}' for a in loop[v])}  median {med:.3f}  ceiling {ceil[v]:.3f}")
print(f"Naibbe control {naibbe:.3f}")
dg.better_hint(svg, X0, Y0, PW, PH, "right", label="readable")
bottom = Y0 + PH + 60
height = dg.footnote(svg, ["scripts/t607_gen.py, t607_loop.py", "T347 Rust solver, order 5, 1M moves x 128 restarts"], dg.host_specs(), [], bottom,
                     "https://github.com/nmoinvaz/voynich-log")
(out / "t607.svg").write_text(svg.finish(height))
