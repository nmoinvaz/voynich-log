"""Drift rho against r for T498's control and mutation text. Usage: t498_graph.py OUTDIR"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as D  # noqa: E402

out = Path(sys.argv[1]); res = json.load(open(out / "t498.json"))
svg = D.Svg(860)
x, y, w, h = 70, 70, 660, 320
D.caption(svg, 16, 24, "Vocabulary drift against the share r of rows changed per quire",
          "Spearman rho of page vocabulary difference against page distance; dot = median of 5 seeds, bar = range.")
X, Y = D.axes(svg, x, y, w, h, (.04, 1.25, "log"), (-.05, .4), "share of rows changed at each new quire, r",
              "drift rho (higher = more drift)", xfmt=lambda v: f"{v:g}", yfmt=lambda v: f"{v:+.1f}")
for L, dash in (("A", "6 4"), ("B", "2 3")):
    v = res["voynich"][L]["drift"][0]
    svg.add(f'<line x1="{x}" y1="{Y(v):.1f}" x2="{x + w}" y2="{Y(v):.1f}" stroke="{D.INK}" stroke-width="1.5" '
            f'stroke-dasharray="{dash}"/>')
    svg.text(x + w + 6, Y(v) + (-1 if L == "A" else 9), f"Voynich {L} {v:+.3f}", size=11, fill=D.INK)


def band(px, rho, shape, color, label):
    svg.line(px, Y(min(rho)), px, Y(max(rho)), color, 2)
    D.marker(svg, shape, px, Y(statistics.median(rho)), color, f"{label}: median {statistics.median(rho):+.3f}")


print("| r | control median | mutation A median | mutation B median |\n|---:|---:|---:|---:|")
series = (("control", "progressive control (A layout)", "square", D.SERIES[0], .965),
          ("grid", "mutated sheet, A", "circle", D.SERIES[1], 1.035))
for key, label, shape, color, off in series:
    pts = [(float(r) * off, g["rho"]) for r, g in res[key].items()]
    svg.add(f'<polyline points="{" ".join(f"{X(r):.1f},{Y(statistics.median(v)):.1f}" for r, v in pts)}" fill="none" '
            f'stroke="{color}" stroke-width="2"/>')
    for r, v in pts: band(X(r), v, shape, color, label)
r = res["chosen"]; held = res["heldout"]["rho"]
band(X(r * 1.1), held, "diamond", D.SERIES[2], "mutated sheet, B held out")
for k, g in res["control"].items():
    print(f"| {k} | {statistics.median(g['rho']):+.3f} | {statistics.median(res['grid'][k]['rho']):+.3f} | "
          f"{f'{statistics.median(held):+.3f}' if float(k) == r else ''} |")
D.callout(svg, X(r * 1.1), Y(statistics.median(held)), "B held out at the chosen r", dx=60, dy=70)
for i, (color, shape, label) in enumerate([(c, s, l) for _, l, s, c, _ in series] + [(D.SERIES[2], "diamond", "mutated sheet, B")]):
    lx = x + 6 + (0, 230, 390)[i]; D.marker(svg, shape, lx, 56, color, label); svg.text(lx + 10, 60, label, size=11, fill=D.INK)
D.better_hint(svg, x, y, w, h, "inside", label="more drift")
height = D.footnote(svg, ["scripts/t498_sheet_mutate.py, seeds 455-459"], D.host_specs(), [], y + h + 30,
                    repo_url="github.com/nmoinvaz/voynich-log")
(out / "drift_r.svg").write_text(svg.finish(height))
