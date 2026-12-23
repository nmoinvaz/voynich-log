"""Compare pooled gap rates on a common color scale and rank agreement by section."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

root = Path(__file__).resolve().parents[1] / "results/t1178/replay"
report = (root / "tables.md").read_text()


def records(heading):
    rows = report.split("## "+heading+"\n")[1].strip().split("\n\n")[0]
    for line in rows.splitlines()[2:]:
        yield [v.strip() for v in line.split("|")[1:-1]]


cells = {(l, r): (keep, fields) for sec, l, r, keep, *fields in records("All pairs") if sec == "All"}
left = list(dict.fromkeys(l for l, _ in cells))
right = list(dict.fromkeys(r for _, r in cells))
summary = list(records("Rank agreement"))
if (len(cells) != 64 or len(left) != 8 or len(right) != 8
        or sum(flag == "yes" for flag, _ in cells.values()) != int(summary[0][1])):
    raise ValueError("pair coverage differs")

svg = g.Svg(1056)
svg.text(18, 27, "Where readers mark a space as doubtful", 18, g.INK, weight="bold")
svg.text(18, 50, "Each cell gives the percent of eligible gaps marked uncertain. Rows end the left piece. Columns begin the right piece.")
svg.text(18, 70, "Darker blue indicates a higher rate on a common scale. Dashes mark pairs with fewer than 30 gaps in either reading.")
for k, title in enumerate(("ZL", "GC2a")):
    offset = 73+k*523
    svg.text(offset-49, 106, title, 15, g.INK, weight="bold")
    for x, r in enumerate(right):
        svg.text(offset+56*x+27, 130, r, 11, g.INK, "middle", "bold")
    for y, l in enumerate(left):
        y0 = 140+34*y
        svg.text(offset-10, y0+21, l, 11, g.INK, "end", "bold")
        for x, r in enumerate(right):
            x0 = offset+56*x
            flag, fields = cells[l, r]
            n, total, share = fields[3*k:3*k+3]
            text, color, opacity = "—", g.GRID, .45
            if flag == "yes":
                percent = float(share)*100
                text = f"{percent:.1f}"
                color, opacity = g.SERIES[0], .03+.65*percent/60
            svg.add(f'<rect x="{x0}" y="{y0}" width="54" height="32" rx="3" fill="{color}" '
                    f'fill-opacity="{opacity:.3f}"><title>{title} {l} → {r} · {n}/{total}</title></rect>')
            svg.text(x0+27, y0+20, text, 11, g.INK, "middle", tabular=True)

svg.text(18, 452, "Agreement across glyph pairs", 15, g.INK, weight="bold")
svg.text(18, 473, "Orange points show Spearman correlations. Gray bars span the middle 95% after exchanging marks within each line.")
x, y = g.axes(svg, 154, 501, 742, 106, (0, 1), (.5, 3.5),
              "Spearman correlation", "Sample", xfmt=lambda v: f"{v:.1f}", yfmt=lambda v: " "*15)
for i, (sec, n, rho, _, _, lo, hi, _, _) in enumerate(summary):
    cy = y(3-i)
    svg.text(145, cy+4, f"{sec} ({n} pairs)", 11, g.INK, "end")
    svg.line(x(float(lo)), cy, x(float(hi)), cy, g.INK_SOFT, 4)
    g.marker(svg, "circle", x(float(rho)), cy, g.SERIES[1], f"{sec} · {rho}")
    svg.text(993, cy+4, f"{float(rho):.3f}", 12, g.INK, "end", "bold", tabular=True)
height = g.footnote(svg, ["T735 gaps", "t745_gaps.py · seed 745"], g.host_specs(),
                    ["Exploratory. The pooled comparison decides. No distances between strokes were measured."],
                    663, "https://github.com/nmoinvaz/voynich-log")
(root / "t745.svg").write_text(svg.finish(height))
