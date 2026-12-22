"""T974: Zipf head-to-body bend C per Voynich cell against natural texts cut to the cell size. Usage: t974_graph.py RESULTSDIR"""
import csv, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as D  # noqa: E402

out = Path(sys.argv[1]); rd = lambda n: list(csv.DictReader(open(out / n)))
sc = {r["cell"]: r for r in rd("scores.csv")}; nat = rd("natural_ZL3b-B.csv")
rows = ["ZL3b-B", "IT2a-B", "ZL3b-A", "IT2a-A"]
svg = D.Svg(860)
D.caption(svg, 16, 24, "Does the Voynich head-to-body bend fall outside natural texts?",
          "C = slope of log frequency on log rank over ranks 11-300 minus the slope over ranks 1-10. C < 0: head flatter than body. Bars: 95% page-block band. Gray: natural min to max at B size.")
x, y, w, step = 130, 84, 700, 44
h = step * (len(rows) + 3)
vals = [float(r["C"]) for r in nat] + [float(sc[c][k]) for c in rows for k in ("C", "band_lo", "band_hi")]
lo_ax, hi_ax = min(vals) - .1, max(vals) + .1
X, _ = D.axes(svg, x, y, w, h, (lo_ax, hi_ax), (0, 0), "C (head flatter than body to the left)", "text", xfmt=lambda v: f"{v:.1f}", yfmt=lambda v: "")
svg.parts.pop()
lo, hi = min(float(r["C"]) for r in nat), max(float(r["C"]) for r in nat)
svg.add(f'<rect x="{X(lo):.1f}" y="{y}" width="{X(hi) - X(lo):.1f}" height="{h}" fill="{D.SERIES[-1]}" opacity=".15"><title>Natural range {lo:.3f} to {hi:.3f} (ZL3b-B size)</title></rect>')
print("| Cell | C | band | natural min / max | call |\n|---|---|---|---|---|")
for i, cn in enumerate(rows):
    cy = y + step * (i + .5); svg.text(x - 10, cy + 4, cn, size=12, fill=D.INK, anchor="end")
    r = sc[cn]; v, a, b = float(r["C"]), float(r["band_lo"]), float(r["band_hi"]); col = D.SERIES[0] if cn.endswith("B") else D.SERIES[1]
    svg.add(f'<line x1="{X(a):.1f}" y1="{cy:.1f}" x2="{X(b):.1f}" y2="{cy:.1f}" stroke="{col}" stroke-width="2"/>')
    svg.add(f'<circle cx="{X(v):.1f}" cy="{cy:.1f}" r="5" fill="{col}"><title>{cn}: C {v:.3f}, band {a:.3f} to {b:.3f}, {r["call"]}</title></circle>')
    print(f"| {cn} | {v:.4f} | {a:.4f} to {b:.4f} | {r['natural_min']} / {r['natural_max']} | {r['call']} |")
kinds = [("Bibles (19)", lambda t: t.startswith("bible:"), 2), ("Pliny, medieval (9)", lambda t: not t.startswith("bible:"), 3)]
for j, (lab, f, si) in enumerate(kinds):
    cy = y + step * (len(rows) + j + .5); svg.text(x - 10, cy + 4, lab, size=12, fill=D.INK, anchor="end")
    for r in nat:
        if f(r["text"]):
            svg.add(f'<circle cx="{X(float(r["C"])):.1f}" cy="{cy:.1f}" r="4" fill="{D.SERIES[si]}" opacity=".75"><title>{r["text"]}: C {float(r["C"]):.3f}</title></circle>')
D.legend(svg, x + w, 66, [("B cells", D.SERIES[0]), ("A cells", D.SERIES[1]), ("Natural texts", D.SERIES[2]), ("Natural range", D.SERIES[-1])])
height = D.footnote(svg, ["scripts/t974_zipfshape.py", "ZL3b-n and IT2a-n P lines; natural: 19 Bibles, Pliny, T652 witnesses with at least the cell's tokens (hashes recorded)", "1,000 page-block draws per cell"], "", [], y + h + 44)
(out / "t974.svg").write_text(svg.finish(height))
