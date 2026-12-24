"""Graph of the T1716 score: mean product of two twins' page z per glyph pair against the null."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_graphs import (INK, SERIES, Svg, axes, better_hint, callout, caption, footnote,  # noqa: E402
                         host_specs, legend, marker)

OUT = Path(__file__).resolve().parents[1] / "results" / "t1716"
GROUPS = (("all", "all pairs"), ("pair ch", "ch / sh"), ("pair o", "o / qo"), ("pair t", "t / k"))
DECIDING, PLANTED, OTHER = SERIES[0], SERIES[2], SERIES[-1]


def main():
    score = {f: json.loads((OUT / f"score_{f}.json").read_text()) for f in ("IT2a", "GC2a")}
    control = json.loads((OUT / "control_IT2a.json").read_text())
    svg = Svg(780)
    caption(svg, 16, 22, "T1716: the twins of a glyph pair lean together on a page",
            "Mean z_j z_k over twin pairs. Short lines: null 99th percentile. Gray line: z moved only "
            "within section and hand.")
    legend(svg, 748, 58, [("IT2a (deciding)", DECIDING), ("GC2a (exploratory)", OTHER),
                          ("planted ±.6 copy (IT2a)", PLANTED)])
    x, y, w, h = 70, 70, 660, 340
    xmap, ymap = axes(svg, x, y, w, h, (0, 4), (-0.25, 0.9), "glyph pair (IT2a value and twin pairs)",
                      "mean product of page z", xfmt=lambda v: "", yfmt=lambda v: f"{v:.1f}")
    svg.line(x, ymap(0), x + w, ymap(0), OTHER, 1)
    print("group      products  IT2a    q99    q99_sec_hand  GC2a    q99    q99_sec_hand")
    for k, (key, label) in enumerate(GROUPS):
        cells = []
        for file, shape, centre, color in (("IT2a", "diamond", k + 0.42, DECIDING),
                                           ("GC2a", "square", k + 0.72, OTHER)):
            row = score[file]["groups"][key]
            strict = score[file]["not_deciding"]["permuted_within_section_hand"][key]
            for q99, ink in ((strict["null_q99"], OTHER), (row["null_q99"], INK)):
                svg.line(xmap(centre - 0.11), ymap(q99), xmap(centre + 0.11), ymap(q99), ink, 2)
            marker(svg, shape, xmap(centre), ymap(row["observed"]), color,
                   f"{label}, {file}: {row['observed']:.3f}, p {row['p']:.4f}")
            cells.append(f"{row['observed']:.3f}   {row['null_q99']:.3f}  {strict['null_q99']:.3f}")
        products = json.loads((OUT / "cells_IT2a.json").read_text())["products"][key]
        value = score["IT2a"]["groups"][key]["observed"]
        svg.text(xmap(k + 0.5), y + h - 26, label, size=12, fill=INK, anchor="middle")
        svg.text(xmap(k + 0.5), y + h - 10, f"{value:.2f} ({products:,} pairs)", size=10, anchor="middle",
                 tabular=True)
        print(f"{label:<10} {products:>8}  {cells[0]}         {cells[1]}")
    for i, draw in enumerate(control["draws"]):
        marker(svg, "circle", xmap(0.12 + (i % 3) * 0.05), ymap(draw["value"]), PLANTED,
               f"planted copy {i}: {draw['value']:.3f}")
    top = score["IT2a"]["groups"]["all"]["observed"]
    callout(svg, xmap(0.42), ymap(top), "above all 10,000 draws", dx=44, dy=-108)
    better_hint(svg, x, y, w, h, "right", label="more shared lean")
    height = footnote(svg, ["t1716.py at 819e8f2c", "IT2a 2a, GC2a 2a"], host_specs(), [], y + h + 34,
                      "https://github.com/nmoinvaz/voynich-log")
    (OUT / "score.svg").write_text(svg.finish(height), encoding="utf-8")


if __name__ == "__main__":
    main()
