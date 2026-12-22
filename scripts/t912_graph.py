"""T912: effect size d of the place statistic per cell and control, and the same numbers as a table on stdout. Usage: t912_graph.py RESULTSDIR"""
import csv, statistics as st, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as D  # noqa: E402

out = Path(sys.argv[1]); rd = lambda n: list(csv.DictReader(open(out / n)))
sc = {r["cell"]: r for r in rd("scores.csv") if r["Q"]}
be = {(r["part"], r["text"]): r for r in rd("beside.csv")}
bib = [float(r["d_base"]) for r in rd("controls_stretches.csv")]
bibh = [float(r["d_held"]) for r in rd("controls_stretches.csv")]
rows = [(f"{k}  ({'B, descriptive' if k.endswith('B') else 'A, not decisive'})", [float(sc[k]["d_base"]), float(sc[k]["d_held"])]) for k in ("ZL3b-B", "IT2a-B", "ZL3b-A")]
rows.append(("IT2a-A  (gate failed, not scored)", []))
rows += [("190 Bible stretches", bib), ("190 Bible stretches, length-held", bibh), ("Naibbe cipher", [float(be[("generated", "naibbe")]["d_base"]), float(be[("generated", "naibbe")]["d_held"])]),
         ("Dante lines (verse)", [float(be[("verse", "dante")]["d_base"]), float(be[("verse", "dante")]["d_held"])])]
svg = D.Svg(860)
D.caption(svg, 16, 24, "Type place in the line interior: plain d clears .03 in B, the length-held d does not",
          "Dark dot = plain null, light dot = length-held null. Dashed line = the rule's d floor .03. IT2a-A failed a gate; the verdict is control-failed.")
x, y, w, step = 290, 84, 540, 30
h = step * len(rows) + 10
X, _ = D.axes(svg, x, y, w, h, (0, .09), (0, 0), "effect size d (line fractions)", "text", xfmt=lambda v: f"{v:.2f}", yfmt=lambda v: "")
svg.parts.pop()
svg.add(f'<line x1="{X(.03):.1f}" y1="{y}" x2="{X(.03):.1f}" y2="{y + h}" stroke="{D.INK}" stroke-width="1.5" stroke-dasharray="5 3"/>')
for i, (name, vals) in enumerate(rows):
    cy = y + 5 + step * (i + .5); svg.text(x - 10, cy + 4, name, size=11, fill=D.INK, anchor="end")
    if not vals: continue
    many = len(vals) > 2
    for j, v in enumerate(vals):
        col = D.SERIES[1] if (many and name.endswith("held")) or (not many and j == 1) else D.SERIES[0]
        svg.add(f'<circle cx="{X(v):.1f}" cy="{cy:.1f}" r="{3.5 if many else 6}" fill="{col}" opacity="{.4 if many else 1}"><title>{D.esc(name)}: {v:.4f}</title></circle>')
    svg.text(X(max(vals)) + 10, cy + 4, (f"median {st.median(vals):.4f}" if many else f"{vals[0]:.3f} / {vals[1]:.3f}"), size=10, fill=D.INK, tabular=True)
D.legend(svg, x + w, 66, [("plain null", D.SERIES[0]), ("length-held null", D.SERIES[1])])
height = D.footnote(svg, ["scripts/t912_template.py", "ZL3b-n and IT2a-n P-lines", "Bible stretches wrapped to ZL3b line counts"], "", [], y + h + 44)
(out / "t912.svg").write_text(svg.finish(height))
print("| Cell | d plain | d length-held | p plain | p length-held | Plain-null interval top |\n|---|---|---|---|---|---|")
for k, r in sc.items(): print(f"| {k} | {r['d_base']} | {r['d_held']} | {r['p_base']} | {r['p_held']} | {r['boot_hi_d_base']} |")
