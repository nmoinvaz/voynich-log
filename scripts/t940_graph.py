"""T940: D_slot (non-adjacent glyph repeat share minus slot-class null) per cell against Bible stretches and generated text. Usage: t940_graph.py RESULTSDIR"""
import csv, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as D  # noqa: E402

def quant(v, f):
    x = f * (len(v) - 1); i = int(x); return v[i] + (v[min(i + 1, len(v) - 1)] - v[i]) * (x - i)


out = Path(sys.argv[1]); rd = lambda n: list(csv.DictReader(open(out / n)))
sc = rd("scores.csv"); pl = {r["cell"]: float(r["D"]) for r in csv.DictReader(open(out.parent / "t936" / "scores.csv"))}; st = [r for r in rd("controls_stretches.csv") if int(r["pos"]) % 2 == 0]; bs = rd("beside.csv")
rows = ["ZL3b-B", "IT2a-B", "ZL3b-A", "IT2a-A"]
svg = D.Svg(860)
D.caption(svg, 16, 24, "Once glyphs keep their slot class, B's repeat share falls inside the Bible range, at its lower edge",
          "D_slot = share of types of 4+ glyphs with a non-adjacent repeat, minus a slot-class shuffle. Gray bar = middle 90% of 57 Bible stretches, ticks = min and max. Dot = cell; ring = the same cell under the plain shuffle (T936).")
x, y, w, step = 120, 84, 710, 44
h = step * (len(rows) + 2)
X, _ = D.axes(svg, x, y, w, h, (-.17, .09), (0, 0), "D_slot (0 = slot-class shuffle; negative = fewer repeats)", "text", xfmt=lambda v: f"{v:.2f}", yfmt=lambda v: "")
svg.parts.pop()
svg.add(f'<line x1="{X(0):.1f}" y1="{y}" x2="{X(0):.1f}" y2="{y + h}" stroke="{D.INK}" stroke-width="1.5"/>')
print("| Cell | D | p_low | Bible min / 5% / 50% / 95% / max | call |\n|---|---|---|---|---|")
for i, cn in enumerate(rows):
    cy = y + step * (i + .5); svg.text(x - 10, cy + 4, cn, size=12, fill=D.INK, anchor="end")
    b = sorted(float(r["D"]) for r in st if r["cell"] == cn); q = lambda f: quant(b, f)
    svg.add(f'<rect x="{X(q(.05)):.1f}" y="{cy - 3:.1f}" width="{X(q(.95)) - X(q(.05)):.1f}" height="6" fill="{D.SERIES[-1]}" opacity=".45"><title>Bible {cn}: 5% {q(.05):.3f}, 95% {q(.95):.3f}</title></rect>')
    for v_, nm in ((b[0], "minimum"), (b[-1], "maximum")):
        svg.add(f'<line x1="{X(v_):.1f}" y1="{cy - 7:.1f}" x2="{X(v_):.1f}" y2="{cy + 7:.1f}" stroke="{D.SERIES[-1]}" stroke-width="2"><title>Bible {nm} {v_:.3f}</title></line>')
    r = next(r for r in sc if r["cell"] == cn); v = float(r["D"]); col = D.SERIES[0] if cn.endswith("B") else D.SERIES[1]
    svg.add(f'<circle cx="{X(v):.1f}" cy="{cy:.1f}" r="5" fill="{col}"><title>{cn}: D {v:.3f}, R {r["R"]}, null {r["null_mean"]}</title></circle>')
    svg.add(f'<circle cx="{X(pl[cn]):.1f}" cy="{cy:.1f}" r="5" fill="none" stroke="{col}" stroke-width="1.5"><title>{cn}: plain-shuffle D {pl[cn]:.3f}</title></circle>')
    print(f"| {cn} | {v:.4f} | {r['p_low']} | {b[0]:.3f} / {q(.05):.3f} / {q(.5):.3f} / {q(.95):.3f} / {b[-1]:.3f} | {r['call']} |")
cy = y + step * (len(rows) + .5)
gen = [r for r in bs if r["part"] == "generated" and r["text"].startswith("timm")]
svg.text(x - 10, cy + 4, "Timm (20)", size=12, fill=D.INK, anchor="end")
for r in gen: svg.add(f'<circle cx="{X(float(r["D_slot"])):.1f}" cy="{cy:.1f}" r="3" fill="{D.SERIES[2]}" opacity=".6"><title>{r["text"]}: D {r["D_slot"]}</title></circle>')
cy2 = cy + step; svg.text(x - 10, cy2 + 4, "Naibbe, Dante", size=12, fill=D.INK, anchor="end")
for r, col in ((next(r for r in bs if r["text"] == "naibbe"), D.SERIES[3]), (next(r for r in bs if r["text"] == "dante"), D.SERIES[4])):
    svg.add(f'<circle cx="{X(float(r["D_slot"])):.1f}" cy="{cy2:.1f}" r="4" fill="{col}"><title>{r["text"]}: D {r["D_slot"]}</title></circle>'); print(f"| {r['text']} | {r['D_slot']} | {r['p_low']} | | {r['call_vs_cell_natural_range']} |")
D.legend(svg, x + w, 66, [("B cells", D.SERIES[0]), ("A cells", D.SERIES[1]), ("Timm", D.SERIES[2]), ("Naibbe", D.SERIES[3]), ("Dante", D.SERIES[4]), ("Bible 5 to 95%", D.SERIES[-1])])
D.callout(svg, X(-.054), y + step * .5, "ZL3b-B -0.054", dx=60, dy=-22)
height = D.footnote(svg, ["scripts/t940_slot.py", "ZL3b-n and IT2a-n running text, types of 4+ glyphs, null mean of 20 slot-class shuffles (5 position bins)", "Bible stretches at each cell's size; Timm, Naibbe, Dante at 23,002 words"], "", [], y + h + 44)
(out / "t940.svg").write_text(svg.finish(height))
