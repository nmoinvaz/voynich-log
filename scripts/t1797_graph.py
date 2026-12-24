"""The heads' and placebo's page gaps against their page-order shuffles, from results/t1797."""
import csv, sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent))
from data_graphs import INK, SERIES, Svg, axes, callout, footnote, host_specs, legend  # noqa: E402

RES = Path(__file__).resolve().parent.parent / "results/t1797"
result = {r["reading"]: r for r in csv.DictReader(open(RES / "result.csv"))}
null = {}
for r in csv.DictReader(open(RES / "null.csv")):
    null.setdefault((r["reading"], r["series"]), {})[round(float(r["bin_low"]) * 1000)] = int(r["shuffles"])
SHUFFLES = 100_000
lo = min(min(v) for v in null.values()) - 1
hi = max(max(v) for v in null.values()) + 2
top = 1.15 * max(max(v.values()) for v in null.values()) / SHUFFLES * 100
HEADS, PLACEBO = SERIES[0], SERIES[-1]

svg = Svg(880)
svg.text(16, 24, "T1797: neighboring recipe pages against 100,000 shuffles of page order", size=15, fill=INK)
svg.text(16, 42, "Gap = chance that heads of neighboring pages match, less the mean over all page pairs. "
                 "Supported needs p <= .005 and D p <= .01; neither reading gets there.", size=11)
legend(svg, 864, 64, [("paragraph heads", HEADS), ("line-2 openers (placebo)", PLACEBO)])
x, w, h = 80, 776, 190
for i, (reading, r) in enumerate(result.items()):
    y = 100 + i * (h + 74)
    svg.text(x, y - 10, f"{reading}: heads {float(r['gap']):+.4f} (p {float(r['p']):.3f}), "
                        f"placebo {float(r['placebo_gap']):+.4f}, D {float(r['D']):+.4f} (p {float(r['p_D']):.3f})",
             size=12, fill=INK)
    xmap, ymap = axes(svg, x, y, w, h, (lo / 1000, hi / 1000), (0, top), "gap (difference in match chance)",
                      "shuffles per .001 bin (%)", xfmt=lambda v: f"{v:+.3f}", yfmt=lambda v: f"{v:.0f}")
    for series, color in (("placebo", PLACEBO), ("heads", HEADS)):
        counts = null[reading, series]
        points = []
        for b in range(lo, hi):
            share = counts.get(b, 0) / SHUFFLES * 100
            points += [f"{xmap(b / 1000):.1f},{ymap(share):.1f}", f"{xmap((b + 1) / 1000):.1f},{ymap(share):.1f}"]
        svg.add(f'<polyline points="{" ".join(points)}" fill="none" stroke="{color}" stroke-width="2"/>')
    for key, color, dash, name in (("placebo_gap", PLACEBO, ' stroke-dasharray="6 4"', "observed placebo"),
                                   ("gap", HEADS, "", "observed heads")):
        px = xmap(float(r[key]))
        svg.add(f'<g><title>{reading} {name} {float(r[key]):+.6f}</title><line x1="{px:.1f}" y1="{y}" '
                f'x2="{px:.1f}" y2="{y + h}" stroke="{color}" stroke-width="3"{dash}/></g>')
    callout(svg, xmap(float(r["gap"])), y + 62, "observed heads", dx=34, dy=-28)
    callout(svg, xmap(float(r["placebo_gap"])), y + 24, "observed placebo", dx=-54, dy=-6)

print("reading  gap      p        placebo  D        p_D      reads")
for reading, r in result.items():
    print(f"{reading:8} {float(r['gap']):+.4f}  {float(r['p']):.4f}  {float(r['placebo_gap']):+.4f}  "
          f"{float(r['D']):+.4f}  {float(r['p_D']):.4f}  {r['reads']}")

height = footnote(svg, ["scripts/t1797_order.py at 076e4db5", "IVTFF ZL3b-n and IT2a-n, $I=S paragraphs"],
                  host_specs(), [], 100 + 2 * h + 74 + 44, repo_url="https://github.com/nmoinvaz/voynich-log")
(RES / "t1797_gap.svg").write_text(svg.finish(height), encoding="utf-8")
