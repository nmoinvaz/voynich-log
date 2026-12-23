"""Draw T387's bump z per text, T387 against the replay. Run from the worktree root."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402
import csv  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
rows = list(csv.DictReader((ROOT / "results/t1135/compare.csv").open()))
z = {(r["text"], r["L"]): (float(r["t387"]), float(r["replay"])) for r in rows if r["table"] == "main" and r["column"] == "z"}
texts = [("Regimen (rhymed, positive)", "Regimen (rhymed)"), ("Bible Latin (prose, negative)", "Bible Latin (prose)"),
         ("Pliny (prose, negative)", "Pliny (prose)"), ("Macer (unrhymed verse, reported)", "Macer (unrhymed)"),
         ("Voynich ZL", "Voynich ZL"), ("Voynich IT2a", "Voynich IT2a")]

W, x, y, w, row = 760, 150, 92, 490, 40
h = row * len(texts)
svg = dg.Svg(W)
dg.caption(svg, 16, 22, "T387 replay: word-ending bump at a lag of 4-12 words",
           "z against 200 within-paragraph shuffles, by number of final letters or glyphs compared (L)")
xm, _ = dg.axes(svg, x, y, w, h, (-1, 8), (0, len(texts)), "bump z", "text", xfmt=lambda v: f"{v:g}", yfmt=lambda v: " " * 17)
for v, label in ((3, "negatives stay under 3"), (5, "positive needs 5")):
    svg.line(xm(v), y, xm(v), y + h, dg.INK_SOFT, 1.5)
    svg.text(xm(v), y - 6, label, size=10, anchor="middle")
print("text                 L  T387  replay")
for i, (key, name) in enumerate(texts):
    gy = y + i * row
    svg.text(x - 8, gy + row / 2 + 4, name, size=11, fill=dg.INK, anchor="end")
    for j, L in enumerate(("2", "3")):
        old, new = z[key, L]
        by = gy + 7 + j * 15
        svg.add(f'<rect x="{min(xm(0), xm(new)):.1f}" y="{by:.1f}" width="{abs(xm(new) - xm(0)):.1f}" height="11" '
                f'fill="{dg.SERIES[j]}"><title>{name}, L {L}: replay z {new}</title></rect>')
        dg.marker(svg, "diamond", xm(old), by + 5.5, dg.SERIES[2], f"{name}, L {L}: T387 z {old}")
        tx = max(xm(new), xm(0)) + 15
        for limit in (xm(3), xm(5)):
            if tx - 7 < limit < tx + 22: tx = limit + 7
        svg.text(tx, by + 9, f"{new:.1f}", size=10, tabular=True)
        print(f"{name:20} {L}  {old:4.1f}  {new:4.1f}")
svg.line(xm(0), y, xm(0), y + h, dg.INK_SOFT)
dg.callout(svg, xm(z["Pliny (prose, negative)", "3"][1]), y + 2 * row + 27.5, "Pliny fails as a negative", dx=110, dy=-4)
dg.callout(svg, xm(z["Regimen (rhymed, positive)", "2"][1]), y + 12.5, "Regimen misses 5 at L 2", dx=130, dy=2)
dg.better_hint(svg, x, y, w, h, "axis", label="stronger")
dg.legend(svg, x + w, y - 26, [("replay, L 2", dg.SERIES[0]), ("replay, L 3", dg.SERIES[1]), ("T387 (diamond)", dg.SERIES[2])])
height = dg.footnote(svg, ["scripts/t387_runon_rhyme.py, T387 at ce811582 and replay at 1483b259"], dg.host_specs(), [],
                     y + h + 40, "github.com/nmoinvaz/voynich-log")
(ROOT / "results/t1135/t1135.svg").write_text(svg.finish(height))
