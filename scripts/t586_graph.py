"""T586: heat map of opening-pair O/E (above x below) for the ten commonest opening glyphs, per language and section.
Usage: python3 -I -B t586_graph.py RESULTS_DIR   (reads t586_A.json, t586_B.json; writes t586.svg)"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_graphs import GRID, INK, INK_SOFT, SERIES, SURFACE, Svg, esc, footnote, host_specs  # noqa: E402

R = Path(sys.argv[1]); CELL, LABEL, PW, GAPX, GAPY = 25, 30, 30 + 250, 26, 56
UP, DOWN = SERIES[0], SERIES[1]
STEPS = ((6.0, "0.62"), (4.0, "0.40"), (2.0, "0.20"))

data = {L: json.loads((R / f"t586_{L}.json").read_text()) for L in "AB"}
tot = {}
for L, d in data.items():
    for s in d["sections"].values():
        for k, c in s["cells"].items(): tot[k.split("|")[0]] = tot.get(k.split("|")[0], 0) + c["O"]
top = sorted(tot, key=lambda g: (-tot[g], g))[:10]
panels = [(L, s) for L in "AB" for s in sorted(data[L]["sections"], key=lambda s: -data[L]["sections"][s]["N"])]
cols = 3; rows = -(-len(panels) // cols); W = 16 + cols * (PW + GAPX)
svg = Svg(W)
svg.text(16, 24, "Opening glyph against the opening above, ten commonest glyphs", size=14, fill=INK, weight="bold")
svg.text(16, 42, "Each cell: observed / expected pairs (line order shuffled within page, 2,000 draws). Row = line above, column = line below. "
         "Shaded where |z| >= 2.", size=10)
x0 = 16; y0 = 120
for k, (L, s) in enumerate(panels):
    px = 16 + (k % cols) * (PW + GAPX); py = y0 + (k // cols) * (LABEL + 10 * CELL + GAPY)
    p = data[L]["sections"][s]
    svg.text(px, py - 22, f"Language {L}, section {s}", size=12, fill=INK)
    svg.text(px, py - 8, f"{p['N']} line pairs  ·  below glyph →", size=10)
    for j, g in enumerate(top): svg.text(px + LABEL + (j + .5) * CELL, py + 6, g, size=10, anchor="middle")
    print(f"\n{L} {s} (N={p['N']}): O/E, rows above, columns below {' '.join(f'{g:>4}' for g in top)}")
    for i, a in enumerate(top):
        cy = py + 14 + i * CELL
        svg.text(px + LABEL - 5, cy + CELL / 2 + 4, a, size=10, anchor="end")
        line = []
        for j, b in enumerate(top):
            c = p["cells"][f"{a}|{b}"]; cx = px + LABEL + j * CELL
            tip = f"{L} {s}: {a} above, {b} below. O {c['O']}, E {c['E']:.1f}" + (f", z {c['z']:.1f}" if c["z"] is not None else "")
            fill = ""
            if c["E"] >= 1 and c["z"] is not None:
                for lim, op in STEPS:
                    if abs(c["z"]) >= lim: fill = f'fill="{UP if c["z"] > 0 else DOWN}" fill-opacity="{op}"'; break
            svg.add(f"<g><title>{esc(tip)}</title>")
            svg.add(f'<rect x="{cx + 1}" y="{cy + 1}" width="{CELL - 2}" height="{CELL - 2}" rx="3" {fill or f"fill=\"{SURFACE}\""} stroke="{GRID}"/>')
            if c["E"] >= 1:
                lab = f"{c['O'] / c['E']:.1f}"; line.append(f"{lab:>4}")
                svg.text(cx + CELL / 2, cy + CELL / 2 + 4, lab, size=9, fill=INK if fill else INK_SOFT, anchor="middle", tabular=True,
                         weight="bold" if fill and abs(c["z"]) >= 4 else "normal")
            else:
                line.append("   .")
                svg.text(cx + CELL / 2, cy + CELL / 2 + 4, "·", size=9, anchor="middle")
            svg.add("</g>")
        print(f"  {a:>3} " + " ".join(line))
ky = 66; kx = W - 16
run = ""
for label, color in (("more than chance", UP), ("less than chance", DOWN)):
    for k, (_, op) in enumerate(reversed(STEPS)):
        run += f'<tspan dx="{18 if run and not k else 1}" font-size="15" fill="{color}" fill-opacity="{op}">\u25a0</tspan>'
    run += f'<tspan dx="5" fill="{INK}">{label}</tspan>'
run += f'<tspan dx="18" fill="{INK}">plain: |z| &lt; 2</tspan>'
svg.add(f'<text x="{kx}" y="{ky}" font-size="11" text-anchor="end">{run}</text>')
svg.text(kx, ky + 16, "darker: |z| 4 and 6 or more  ·  · = fewer than 1 expected", size=10, anchor="end")
bottom = y0 + rows * (LABEL + 10 * CELL + GAPY)
h = footnote(svg, ["ZL3b-n running-text lines", "scripts/t586_openings.py, seed 586"], host_specs(),
             ["small sections hold few pairs: cells with 1 to 5 expected are noisy", "ten glyphs chosen across A and B pooled"], bottom)
(R / "t586.svg").write_text(svg.finish(h))
print("\nwrote", R / "t586.svg")
