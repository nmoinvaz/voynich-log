"""T928: L (common-band minus rare-band left-neighbor freedom) per cell against Bible stretches and generated text. Usage: t928_graph.py RESULTSDIR"""
import csv, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as D  # noqa: E402

def quant(v, f):
    x = f * (len(v) - 1); i = int(x); return v[i] + (v[min(i + 1, len(v) - 1)] - v[i]) * (x - i)


out = Path(sys.argv[1]); rd = lambda n: list(csv.DictReader(open(out / n)))
sc = rd("scores.csv"); st = [r for r in rd("controls_stretches.csv") if int(r["pos"]) % 2 == 0]; bs = rd("beside.csv")
rows = ["ZL3b-B", "IT2a-B", "ZL3b-A", "IT2a-A"]
svg = D.Svg(860)
D.caption(svg, 16, 24, "The manuscript's common words are less free on their left than its rare words; every Bible stretch is the other way",
          "L = X_common - X_rare of distinct left neighbors against a shuffle. Gray bar = middle 90% of 57 Bible stretches at the cell's size, tick = minimum. Dot = manuscript cell.")
x, y, w, step = 120, 84, 710, 44
h = step * (len(rows) + 2)
X, _ = D.axes(svg, x, y, w, h, (-.2, .45), (0, 0), "L (natural text is above +.06; 0 = shuffle)", "text", xfmt=lambda v: f"{v:.1f}", yfmt=lambda v: "")
svg.parts.pop()
svg.add(f'<line x1="{X(0):.1f}" y1="{y}" x2="{X(0):.1f}" y2="{y + h}" stroke="{D.INK}" stroke-width="1.5"/>')
print("| Cell | L | p_low | Bible 5% / 50% / min | call |\n|---|---|---|---|---|")
for i, cn in enumerate(rows):
    cy = y + step * (i + .5); svg.text(x - 10, cy + 4, cn, size=12, fill=D.INK, anchor="end")
    b = sorted(float(r["L"]) for r in st if r["cell"] == cn); q = lambda f: quant(b, f)
    svg.add(f'<rect x="{X(q(.05)):.1f}" y="{cy - 3:.1f}" width="{X(q(.95)) - X(q(.05)):.1f}" height="6" fill="{D.SERIES[-1]}" opacity=".45"><title>Bible {cn}: 5% {q(.05):.3f}, 95% {q(.95):.3f}</title></rect>')
    svg.add(f'<line x1="{X(b[0]):.1f}" y1="{cy - 7:.1f}" x2="{X(b[0]):.1f}" y2="{cy + 7:.1f}" stroke="{D.SERIES[-1]}" stroke-width="2"><title>Bible maximum {b[0]:.3f}</title></line>')
    r = next(r for r in sc if r["cell"] == cn); v = float(r["L_left"]); col = D.SERIES[0] if cn.endswith("B") else D.SERIES[1]
    svg.add(f'<circle cx="{X(v):.1f}" cy="{cy:.1f}" r="5" fill="{col}"><title>{cn}: L {v:.3f}, X_common {r["X_common_left"]}, X_rare {r["X_rare_left"]}</title></circle>')
    print(f"| {cn} | {v:.4f} | {r['p_low']} | {q(.05):.3f} / {q(.5):.3f} / {b[0]:.3f} | {r['call']} |")
cy = y + step * (len(rows) + .5)
gen = [r for r in bs if r["part"] == "generated" and r["text"].startswith("timm")]
svg.text(x - 10, cy + 4, "Timm (20)", size=12, fill=D.INK, anchor="end")
for r in gen: svg.add(f'<circle cx="{X(float(r["L_left"])):.1f}" cy="{cy:.1f}" r="3" fill="{D.SERIES[2]}" opacity=".6"><title>{r["text"]}: L {r["L_left"]}</title></circle>')
cy2 = cy + step; svg.text(x - 10, cy2 + 4, "Naibbe, Dante", size=12, fill=D.INK, anchor="end")
for r, col in ((next(r for r in bs if r["text"] == "naibbe"), D.SERIES[3]), (next(r for r in bs if r["text"] == "dante"), D.SERIES[4])):
    svg.add(f'<circle cx="{X(float(r["L_left"])):.1f}" cy="{cy2:.1f}" r="4" fill="{col}"><title>{r["text"]}: L {r["L_left"]}</title></circle>'); print(f"| {r['text']} | {r['L_left']} | {r['p_low']} | | {r['call_vs_cell_natural_range']} |")
D.legend(svg, x + w, 66, [("B cells", D.SERIES[0]), ("A cells", D.SERIES[1]), ("Timm", D.SERIES[2]), ("Naibbe", D.SERIES[3]), ("Dante", D.SERIES[4]), ("Bible 5 to 95%", D.SERIES[-1])])
D.callout(svg, X(-.113), y + step * .5, "ZL3b-B -0.11", dx=60, dy=-22)
height = D.footnote(svg, ["scripts/t928_burst.py", "ZL3b-n and IT2a-n running text, distinct left neighbors, top 300 types", "Bible stretches at each cell's size; Timm, Naibbe, Dante at 23,002 words"], "", [], y + h + 44)
(out / "t928.svg").write_text(svg.finish(height))
