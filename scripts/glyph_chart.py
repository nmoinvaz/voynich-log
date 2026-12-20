"""Bar chart of glyph shares in Currier A and B from glyph_dist.json; prints the same numbers."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from data_graphs import INK, SERIES, Svg, axes, callout, caption, footnote, legend, bar_path  # noqa: E402

rows = [r for r in json.load(open(Path(__file__).parent / "glyph_dist.json")) if (r["A"] + r["B"]) / 2 >= 0.001]
svg = Svg(760)
top = caption(svg, 16, 22, "Voynich glyph frequencies, Currier A vs B",
              "Share of all glyphs in paragraph text (ZL transliteration). Benches ch sh cth ckh cph as one glyph. "
              "Most common first.")
legend(svg, 744, top - 14, [("Currier A (46k glyphs)", SERIES[0]), ("Currier B (106k glyphs)", SERIES[1])])
x, y, w, row = 96, top, 620, 22
h = row * len(rows)
xm, ym = axes(svg, x, y, w, h, (0, 25), (0, len(rows)), "share of glyphs (%)", "glyph, most common first",
              xfmt=lambda v: f"{v:g}%", yfmt=lambda v: "\u2007" * 5)
print("| Glyph | A | B |\n|---|---:|---:|")
for i, r in enumerate(rows):
    ry = y + i * row + 3
    svg.text(x - 8, ry + 12, r["glyph"], size=12, fill=INK, anchor="end", weight="bold")
    for k, (L, color) in enumerate((("A", SERIES[0]), ("B", SERIES[1]))):
        bw = max(xm(100 * r[L]) - x, 1)
        svg.add(f'<path d="{bar_path(x, ry + k * 8, bw, 7)}" fill="{color}"><title>{r["glyph"]} in {L}: '
                f'{100 * r[L]:.2f}%</title></path>')
    print(f"| {r['glyph']} | {r['A']:.2%} | {r['B']:.2%} |")
for g, label, dx in (("e", "e: +68% in B", 40), ("o", "o: -30% in B", 40), ("i", "i: only inside words", 60)):
    i = [r["glyph"] for r in rows].index(g); r = rows[i]
    callout(svg, xm(100 * max(r["A"], r["B"])) + 12, y + i * row + 10, label, dx=dx, dy=0)
height = footnote(svg, ["ZL3b-n.txt (repo voynich_20261028/data)", "152,256 glyphs, 34,271 words"], "", [],
                  y + h + 44)
out = Path(sys.argv[1]); out.write_text(svg.finish(height)); print(out)
