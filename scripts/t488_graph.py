"""T488: band repeat ratios of Voynich A, B and the planted controls. Usage: t488_graph.py OUTDIR"""
import json, math, sys
from pathlib import Path
import data_graphs as dg

out = Path(sys.argv[1])
c = json.load(open(out / "control.json"))
series = [("Voynich A", [[c["voynich"]["A"][0]]]), ("Voynich B", [[c["voynich"]["B"][0]]])]
series += [(f"planted {L}", [[x["b"][0] for x in c[L]]]) for L in ("Latin", "Arabic", "Tagalog")]
tol = c["tol"]

svg = dg.Svg(900)
svg.text(20, 26, "Same-word repeats by lag band: Voynich and planted controls", size=14, fill=dg.INK)
svg.text(20, 43, "Ratio to the within-page shuffle. Planted: mean and range of 20 held-out windows. "
         f"Boxes: {', '.join(f'{t:.2f}' for t in tol)} in log ratio, the best triple; none qualifies.", size=10)
X, Y, W, H = 70, 80, 800, 330
_, ymap = dg.axes(svg, X, Y, W, H, (0, 3), (1, 8, "log"), "lag band", "same-word ratio (log scale)",
                  xfmt=lambda v: "", yfmt=lambda v: f"{v:g}")
rows = []
for b, name in enumerate(("lag 1", "lags 2-4", "lags 5-10")):
    svg.text(X + (b + .5) * W / 3, Y + H + 18, name, size=11, fill=dg.INK, anchor="middle")
    for i, (label, data) in enumerate(series):
        v = [r[b] for r in data[0]]
        m = sum(v) / len(v)
        x = X + (b + .5) * W / 3 + (i - 2) * 34
        color = dg.SERIES[i]
        if i:  # the box is where a model must fall when this is the held-out target
            top, bot = ymap(m * math.exp(tol[b])), ymap(max(1, m * math.exp(-tol[b])))
            svg.add(f'<rect x="{x - 13:.1f}" y="{top:.1f}" width="26" height="{bot - top:.1f}" rx="3" '
                    f'fill="{color}" fill-opacity="0.18" stroke="{color}" stroke-width="1"/>')
        if len(v) > 1:
            svg.add(f'<line x1="{x:.1f}" y1="{ymap(min(v)):.1f}" x2="{x:.1f}" y2="{ymap(max(v)):.1f}" '
                    f'stroke="{color}" stroke-width="2"/>')
        dg.marker(svg, "circle" if i > 1 else "square", x, ymap(m), color, f"{label}, {name}: {m:.2f}")
        svg.text(x, min(ymap(max(v)), ymap(m * math.exp(tol[b] if i else 0))) - 7, f"{m:.2f}", size=10, fill=dg.INK, anchor="middle")
        rows.append((label, name, m, min(v), max(v)))
dg.legend(svg, 870, 66, [(label, dg.SERIES[i]) for i, (label, _) in enumerate(series)])
end = dg.footnote(svg, ["Voynich: ZL3b paragraph words", "planted: 2-letter chunks, k 8, p .8, W 10",
                        "t488_graph.py on results/t488/control.json"], None, ["control failed: no Bible was scored"],
                  Y + H + 30, "https://github.com/nmoinvaz/voynich-log")
(out / "t488_bands.svg").write_text(svg.finish(end))
print("| text | band | mean | min | max |\n|---|---|---:|---:|---:|")
for r in rows:
    print(f"| {r[0]} | {r[1]} | {r[2]:.2f} | {r[3]:.2f} | {r[4]:.2f} |")
