"""Drift rho and traits missed against r, T503 beside T498. Usage: t503_graph.py RESULTSDIR"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as D  # noqa: E402

root = Path(sys.argv[1])
res = {t: json.load(open(root / t / f"{t}.json")) for t in ("t498", "t503")}
svg = D.Svg(860)
x, w, h = 70, 640, 280
D.caption(svg, 16, 24, "Sheet revisions weighted toward common parts, against uniform revisions",
          "Dot = median of 5 seeds, bar = range. r is the share of rows revised at each new quire.")
series = (("t498", "uniform edit (T498)", "square", D.SERIES[0], .965),
          ("t503", "common-part edit (T503)", "circle", D.SERIES[1], 1.035))
for i, (_, label, shape, color, _) in enumerate(series + (("", "T503, B held out", "diamond", D.SERIES[2], 0),)):
    lx = x + 6 + 230 * i; D.marker(svg, shape, lx, 62, color, label); svg.text(lx + 10, 66, label, size=11, fill=D.INK)


def band(px, Y, v, shape, color, label):
    svg.line(px, Y(min(v)), px, Y(max(v)), color, 2)
    D.marker(svg, shape, px, Y(statistics.median(v)), color, f"{label}: median {statistics.median(v):g}")


def panel(y, key, yrange, ylabel, yfmt, refs):
    X, Y = D.axes(svg, x, y, w, h, (.04, 1.25, "log"), yrange, "share of rows changed at each new quire, r", ylabel,
                  xfmt=lambda v: f"{v:g}", yfmt=yfmt)
    for value, dash, label in refs:
        svg.add(f'<line x1="{x}" y1="{Y(value):.1f}" x2="{x + w}" y2="{Y(value):.1f}" stroke="{D.INK}" stroke-width="1.5" '
                f'stroke-dasharray="{dash}"/>')
        svg.text(x + w + 6, Y(value) + 4, label, size=11, fill=D.INK)
    for t, label, shape, color, off in series:
        pts = [(float(r) * off, g[key]) for r, g in res[t]["grid"].items()]
        svg.add(f'<polyline points="{" ".join(f"{X(r):.1f},{Y(statistics.median(v)):.1f}" for r, v in pts)}" fill="none" '
                f'stroke="{color}" stroke-width="2"/>')
        for r, v in pts: band(X(r), Y, v, shape, color, label)
    new = res["t503"]; r = new["chosen"]
    if "heldout" in new:
        held = new["heldout"][key]
        band(X(r * 1.13), Y, held, "diamond", D.SERIES[2], "T503, B held out")
    return X, Y, r


rho = res["t503"]["voynich"]["A"]["drift"][0]
X, Y, r = panel(90, "rho", (-.1, .6), "drift rho, A layout", lambda v: f"{v:+.1f}",
                [(rho, "6 4", f"Voynich A {rho:+.3f}"), (.1, "2 3", "match, 0.1")])
med = statistics.median(res["t503"]["grid"][str(r)]["rho"])
D.callout(svg, X(r * 1.035), Y(med), f"chosen r = {r}: {med:+.3f}", dx=50, dy=80)
D.better_hint(svg, x, 90, w, h, "inside", label="more drift")
X, Y, r = panel(450, "seeds", (0, 10), "traits missed (of 12), lower is better", lambda v: f"{v:g}",
                [(4, "6 4", "bar, 4")])
med = res["t503"]["grid"][str(r)]["median"]
D.callout(svg, X(r * 1.035), Y(med), f"chosen r = {r}: {med:g} missed", dx=50, dy=70)
D.better_hint(svg, x, 450, w, h, "inside", label="fewer", reverse=True)

print("| r | T498 rho | T503 rho | T498 missed | T503 missed |\n|---:|---:|---:|---:|---:|")
for k, g in res["t503"]["grid"].items():
    old = res["t498"]["grid"][k]
    print(f"| {k} | {statistics.median(old['rho']):+.3f} | {statistics.median(g['rho']):+.3f} | {old['median']} | {g['median']} |")
height = D.footnote(svg, ["scripts/t498_sheet_mutate.py and t503_sheet_common.py, seeds 455-459"], D.host_specs(), [],
                    450 + h + 50, repo_url="github.com/nmoinvaz/voynich-log")
(root / "t503" / "drift_miss_r.svg").write_text(svg.finish(height))
