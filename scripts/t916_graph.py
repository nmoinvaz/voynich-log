"""T916: R per class for the two B readings against natural and generated text, plus the same numbers as a table. Usage: t916_graph.py RESULTSDIR"""
import csv, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as D  # noqa: E402

out = Path(sys.argv[1]); rd = lambda n: list(csv.DictReader(open(out / n)))
sc = rd("scores.csv"); st = [r for r in rd("controls_stretches.csv") if r["size"] == "B"]; gen = [r for r in rd("beside.csv") if r["part"] == "generated"]
CL = ["G", "Q", "C", "Y", "N", "L"]
svg = D.Svg(860)
D.caption(svg, 16, 24, "Line quota of word classes: the manuscript's B lines are no more even than shuffled text",
          "Dot = R per reading with 95% page-bootstrap interval. Gray bar = middle 90% of 95 Bible stretches, light dots = 21 Timm and Naibbe texts. Dashed = quota bar .88, solid = chance 1.")
x, y, w, step = 90, 84, 740, 50
h = step * 6 + 10
X, _ = D.axes(svg, x, y, w, h, (.7, 1.4), (0, 0), "R = observed / exchanged-label expectation (below 1 is even)", "class", xfmt=lambda v: f"{v:.1f}", yfmt=lambda v: "")
svg.parts.pop()
for v, dash in ((.88, "5 3"), (1.0, "")):
    svg.add(f'<line x1="{X(v):.1f}" y1="{y}" x2="{X(v):.1f}" y2="{y + h}" stroke="{D.INK}" stroke-width="1.5" {"stroke-dasharray=%s" % chr(34) + dash + chr(34) if dash else ""}/>')
print("| Class | IT2a-B R (interval) | ZL3b-B R (interval) | Bible 5% / 50% / 95% | Timm and Naibbe min / max |\n|---|---|---|---|---|")
for i, cn in enumerate(CL):
    cy = y + 5 + step * (i + .5); svg.text(x - 10, cy + 4, cn, size=12, fill=D.INK, anchor="end")
    b = sorted(float(r["R"]) for r in st if r["class"] == cn); q = lambda f: b[int(f * (len(b) - 1))]
    svg.add(f'<rect x="{X(q(.05)):.1f}" y="{cy - 3:.1f}" width="{X(q(.95)) - X(q(.05)):.1f}" height="6" fill="{D.SERIES[-1]}" opacity=".45"><title>Bible B-size stretches {cn}: 5% {q(.05):.3f}, 95% {q(.95):.3f}</title></rect>')
    g = [float(r["R"]) for r in gen if r["class"] == cn]
    for v in g: svg.add(f'<circle cx="{X(v):.1f}" cy="{cy + 14:.1f}" r="2.5" fill="{D.SERIES[2]}" opacity=".5"><title>Timm or Naibbe {cn}: {v:.3f}</title></circle>')
    cells = []
    for j, rdg in enumerate(("IT2a-B", "ZL3b-B")):
        r = next(r for r in sc if r["cell"] == rdg and r["class"] == cn); v, lo, hi = float(r["R"]), float(r["R_lo"]), float(r["R_hi"]); yy = cy - 9 + j * 0
        yy = cy - 12 + 6 * j
        svg.add(f'<line x1="{X(lo):.1f}" y1="{yy:.1f}" x2="{X(hi):.1f}" y2="{yy:.1f}" stroke="{D.SERIES[j]}" stroke-width="2"/>')
        svg.add(f'<circle cx="{X(v):.1f}" cy="{yy:.1f}" r="4" fill="{D.SERIES[j]}"><title>{rdg} {cn}: R {v:.3f} [{lo:.3f}, {hi:.3f}]</title></circle>'); cells.append(f"{v:.3f} ({lo:.3f} to {hi:.3f})")
    print(f"| {cn} | {cells[0]} | {cells[1]} | {q(.05):.3f} / {q(.5):.3f} / {q(.95):.3f} | {min(g):.3f} / {max(g):.3f} |")
D.legend(svg, x + w, 66, [("IT2a-B", D.SERIES[0]), ("ZL3b-B", D.SERIES[1]), ("Timm, Naibbe", D.SERIES[2]), ("Bible 5 to 95%", D.SERIES[-1])])
D.callout(svg, X(.91), y + 5 + step * 2.5 - 12, "C is the only class under 1", dx=40, dy=-14)
height = D.footnote(svg, ["scripts/t916_quota.py", "ZL3b-n and IT2a-n P-lines, B pages, 7+ word lines, interior words", "Bible stretches wrapped to ZL3b B line counts"], "", ["Bible controls failed: 13 to 31 of 190 natural stretches call quota per class (bar 9)."], y + h + 44)
(out / "t916.svg").write_text(svg.finish(height))
