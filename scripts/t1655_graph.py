"""Graph of the T1655 score: D on versos minus D on rectos by group and glyph pair, with intervals."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_graphs import (GRID, INK, INK_SOFT, SERIES, Svg, axes, better_hint, callout, caption,  # noqa: E402
                         footnote, host_specs, legend, marker)

OUT = Path(__file__).resolve().parents[1] / "results" / "t1655"
GROUPS = (("all", "all pages"), ("Currier A", "Currier A"), ("Currier B", "Currier B"))
ROWS = ((None, "all 3"), ("ch", "ch/sh"), ("o", "o/qo"), ("t", "t/k"))
FILES = (("GC2a", "GC2a (deciding: all pages, all 3)", SERIES[0]), ("IT2a", "IT2a (exploratory)", SERIES[-1]))
BAND = 0.03


def main():
    score = json.loads((OUT / "score.json").read_text())
    svg = Svg(780)
    deciding = score["GC2a"]["all"]["result"]
    caption(svg, 16, 22, f"T1655: {score['verdict']}, the line drift differs by side by less than {BAND}",
            f"GC2a, all pages: {deciding['diff']:+.4f} ({deciding['low']:+.4f} to {deciding['high']:+.4f}). "
            "95% page bootstrap intervals. Lines at -.03 and +.03 are the refuted band.")
    legend(svg, 764, 62, [(label, color) for _, label, color in FILES])
    x, y, w, h = 84, 76, 672, 340
    xmap, ymap = axes(svg, x, y, w, h, (0, 12), (-0.12, 0.16), "page group and glyph pair",
                      "D on versos minus D on rectos (line fraction)",
                      xfmt=lambda v: "", yfmt=lambda v: f"{v:+.2f}" if abs(v) > 1e-9 else "0")
    svg.line(x, ymap(0), x + w, ymap(0), INK_SOFT)
    for edge in (-BAND, BAND):
        svg.add(f'<line x1="{x}" y1="{ymap(edge):.1f}" x2="{x + w}" y2="{ymap(edge):.1f}" stroke="{INK_SOFT}" '
                'stroke-width="1" stroke-dasharray="5 4"/>')
    marks = {}
    print("file  group      pair   difference  low      high")
    for g, (key, title) in enumerate(GROUPS):
        if g:
            svg.line(xmap(4 * g), y, xmap(4 * g), y + h, GRID)
        svg.text(xmap(4 * g + 2), y + 16, title, size=11, fill=INK, anchor="middle")
        for i, (glyph, label) in enumerate(ROWS):
            centre = xmap(4 * g + i + 0.5)
            svg.text(centre, y + h + 16, label, size=10, anchor="middle")
            for f, (name, _, color) in enumerate(FILES):
                result = score[name][key]["result"]
                row = result if glyph is None else result["glyphs"][glyph]
                px = centre - 7 + 14 * f
                svg.line(px, ymap(row["low"]), px, ymap(row["high"]), color, 2)
                marker(svg, "circle", px, ymap(row["diff"]), color,
                       f"{name} {title} {label}: {row['diff']:+.4f} ({row['low']:+.4f} to {row['high']:+.4f})")
                marks[name, key, glyph] = (px, ymap(row["diff"]))
                print(f"{name}  {title:<10} {label:<6} {row['diff']:+.4f}     {row['low']:+.4f}  {row['high']:+.4f}")
    callout(svg, *marks["GC2a", "all", None], "verdict value", dx=14, dy=100)
    callout(svg, *marks["GC2a", "all", "o"], "o/qo excludes 0 (not deciding)", dx=14, dy=72)
    better_hint(svg, x, y, w, h, "inside", label="versos drift more")
    height = footnote(svg, ["t1655.py at 905cfea2", "GC2a 2a", "IT2a 2a"], host_specs(), [], y + h + 46,
                      "https://github.com/nmoinvaz/voynich-log")
    (OUT / "score.svg").write_text(svg.finish(height), encoding="utf-8")


if __name__ == "__main__":
    main()
