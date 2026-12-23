"""Graph of the T1642 score: b_c per glyph pair, with and without paragraph first lines."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_graphs import (GRID, INK, SERIES, Svg, axes, better_hint, callout, caption,  # noqa: E402
                         footnote, host_specs, legend, marker, pct)

OUT = Path(__file__).resolve().parents[1] / "results" / "t1642"
ROWS = (("pooled", "pooled (decides)"), ("ch", "ch / sh"), ("o", "o / qo"), ("t", "t / k"))
ARMS = (("GC2a, all lines", "GC2a", "main", "all", SERIES[0], "circle"),
        ("GC2a, without first lines", "GC2a", "other", "without first lines", SERIES[1], "square"),
        ("IT2a, all lines (exploratory)", "IT2a", "main", "all", SERIES[-1], "diamond"))
BAND = 0.03


def main():
    score = json.loads((OUT / "score.json").read_text())
    svg = Svg(820)
    caption(svg, 16, 22, "T1642: pooled b_c is above 0, but the pairs disagree and first lines matter",
            "Change in A-form share from a paragraph's first glyph to its last, at a fixed place on the line. "
            "95% intervals.")
    legend(svg, 804, 62, [(name, color) for name, _, _, _, color, _ in ARMS])
    x, y, w, h = 130, 78, 598, 330
    xmap, ymap = axes(svg, x, y, w, h, (-0.2, 0.45), (0, 4), "b_c (change in A-form share)", "glyph pair",
                      xfmt=lambda v: f"{v:+.1f}" if v else "0", yfmt=lambda v: "")
    svg.add(f'<rect x="{xmap(-BAND):.1f}" y="{y}" width="{xmap(BAND) - xmap(-BAND):.1f}" height="{h}" '
            f'fill="{GRID}"/>')
    svg.line(xmap(0), y, xmap(0), y + h, INK)
    svg.text(xmap(0), y + h - 6, "±.03 band", size=10, anchor="middle")
    print("row               series                          b_c       low       high")
    for i, (key, label) in enumerate(ROWS):
        centre = ymap(3.5 - i)
        svg.text(x - 8, centre + 4, label, size=11, fill=INK, anchor="end")
        for j, (name, file, part, group, color, shape) in enumerate(ARMS):
            row = score[file][part][group][key]
            py = centre + (j - 1) * 17
            svg.line(xmap(row["c_low"]), py, xmap(row["c_high"]), py, color, 2)
            marker(svg, shape, xmap(row["b_c"]), py, color,
                   f"{label}, {name}: b_c {row['b_c']:+.4f} ({row['c_low']:+.4f} to {row['c_high']:+.4f})")
            svg.text(x + w - 4, py + 4, f"{row['b_c']:+.3f}", size=10, anchor="end", tabular=True)
            print(f"{label:<17} {name:<30}  {row['b_c']:+.4f}   {row['c_low']:+.4f}   {row['c_high']:+.4f}")
    ch = score["GC2a"]["other"]["without first lines"]["ch"]
    whole = score["GC2a"]["main"]["all"]["ch"]
    callout(svg, xmap(ch["b_c"]), ymap(2.5), f"ch / sh {pct(ch['b_c'], whole['b_c'])} without first lines",
            dx=-70, dy=-22)
    better_hint(svg, x, y, w, h, "axis", label="build-up")
    height = footnote(svg, ["t1642.py at 86547d6e", "GC2a 2a, IT2a 2a"], host_specs(), [], y + h + 40,
                      "https://github.com/nmoinvaz/voynich-log")
    (OUT / "score.svg").write_text(svg.finish(height), encoding="utf-8")


if __name__ == "__main__":
    main()
