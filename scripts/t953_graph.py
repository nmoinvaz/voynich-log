"""T953: line-fill ratio R per Voynich cell against 17 medieval witnesses. Usage: t953_graph.py RESULTSDIR"""
import csv, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as D  # noqa: E402

out = Path(sys.argv[1]); rd = lambda n: list(csv.DictReader(open(out / n)))
sc = {r["cell"]: r for r in rd("scores.csv")}; nat = [r for r in rd("natural.csv") if r["used"] == "yes"]; bs = rd("beside.csv")
rows = ["ZL3b-B", "IT2a-B", "ZL3b-A", "IT2a-A"]
svg = D.Svg(860)
D.caption(svg, 16, 24, "Voynich B lines fit a width, but more loosely than every medieval prose witness",
          "R = CV of interior line glyph totals / CV after shuffling words within each paragraph (word counts per line kept). R = 1: no fit. Dots: Voynich cells and 17 medieval witnesses. Gray bar: natural range, min to max.")
x, y, w, step = 130, 84, 700, 44
h = step * (len(rows) + 1)
X, _ = D.axes(svg, x, y, w, h, (0, 1.1), (0, 0), "R (1 = shuffle level; lower = lines fit a width more tightly)", "text", xfmt=lambda v: f"{v:.1f}", yfmt=lambda v: "")
svg.parts.pop()
lo, hi = min(float(r["R"]) for r in nat), max(float(r["R"]) for r in nat)
svg.add(f'<rect x="{X(lo):.1f}" y="{y}" width="{X(hi) - X(lo):.1f}" height="{h}" fill="{D.SERIES[-1]}" opacity=".15"><title>Natural range {lo:.3f} to {hi:.3f}</title></rect>')
svg.add(f'<line x1="{X(1):.1f}" y1="{y}" x2="{X(1):.1f}" y2="{y + h}" stroke="{D.INK}" stroke-width="1.5"/>')
print("| Cell | R | null rel. sd | p_low | EVA-unit R | gap lines out R | call |\n|---|---|---|---|---|---|---|")
for i, cn in enumerate(rows):
    cy = y + step * (i + .5); svg.text(x - 10, cy + 4, cn, size=12, fill=D.INK, anchor="end")
    r = sc[cn]; v = float(r["R"]); col = D.SERIES[0] if cn.endswith("B") else D.SERIES[1]
    svg.add(f'<circle cx="{X(v):.1f}" cy="{cy:.1f}" r="5" fill="{col}"><title>{cn}: R {v:.3f}, null relative sd {r["null_rel_sd"]}, {r["interior_lines"]} lines</title></circle>')
    e = next(b for b in bs if b["cell"] == cn and b["part"].startswith("EVA")); g = next(b for b in bs if b["cell"] == cn and b["part"].startswith("lines"))
    print(f"| {cn} | {v:.4f} | {r['null_rel_sd']} | {r['p_low']} | {e['R']} | {g['R']} | {r['call']} |")
cy = y + step * (len(rows) + .5); svg.text(x - 10, cy + 4, "Medieval (17)", size=12, fill=D.INK, anchor="end")
for r in sorted(nat, key=lambda r: float(r["R"])):
    svg.add(f'<circle cx="{X(float(r["R"])):.1f}" cy="{cy:.1f}" r="4" fill="{D.SERIES[2]}" opacity=".75"><title>{r["witness"]}: R {float(r["R"]):.3f}, {r["interior_lines"]} lines</title></circle>')
print("\n| Witness | lines | R |\n|---|---|---|"); [print(f"| {r['witness']} | {r['interior_lines']} | {float(r['R']):.4f} |") for r in sorted(nat, key=lambda r: float(r["R"]))]
D.legend(svg, x + w, 66, [("B cells", D.SERIES[0]), ("A cells", D.SERIES[1]), ("Medieval", D.SERIES[2]), ("Natural range", D.SERIES[-1])])
D.callout(svg, X(1.03), cy, "P1 (verse) 1.03", dx=-60, dy=-26)
height = D.footnote(svg, ["scripts/t953_fill.py", "ZL3b-n and IT2a-n paragraphs of 4+ lines, clean interior lines; medieval from T652 sources (202 hashes recorded)", "1,000 shuffles per cell and witness"], "", [], y + h + 44)
(out / "t953.svg").write_text(svg.finish(height))
