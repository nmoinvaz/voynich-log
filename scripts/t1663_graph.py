"""Graph of the T1663 score: mean squared page z per group against the permutation null."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_graphs import (INK, SERIES, Svg, axes, better_hint, callout, caption, footnote,  # noqa: E402
                         host_specs, legend, marker)

OUT = Path(__file__).resolve().parents[1] / "results" / "t1663"
GROUPS = (("all", "all cells"), ("pair ch", "ch / sh"), ("pair o", "o / qo"), ("pair t", "t / k"),
          ("language A", "Currier A"), ("language B", "Currier B"))
DECIDING, STRICT, PLANTED, OTHER = SERIES[0], SERIES[1], SERIES[2], SERIES[-1]


def main():
    score = {f: json.loads((OUT / f"score_{f}.json").read_text()) for f in ("IT2a", "GC2a")}
    control = json.loads((OUT / "control_IT2a.json").read_text())
    svg = Svg(780)
    caption(svg, 16, 22, "T1663: with the word held fixed, pages lean to one twin form",
            "Mean z² over page x pair cells. Short line: IT2a permutation 99th percentile. 1 is what chance gives.")
    legend(svg, 748, 58, [("IT2a (deciding)", DECIDING), ("IT2a, section and hand also held", STRICT),
                          ("GC2a (exploratory)", OTHER), ("planted ±.4 copy", PLANTED)])
    x, y, w, h = 70, 70, 660, 340
    xmap, ymap = axes(svg, x, y, w, h, (0, 6), (0, 6), "group (IT2a value and cells scored)", "mean z² (squared page lean)",
                      xfmt=lambda v: "", yfmt=lambda v: f"{v:g}")
    svg.line(x, ymap(1), x + w, ymap(1), OTHER, 1)
    print("group        cells  null_q99  IT2a    section_hand  GC2a")
    for k, (key, label) in enumerate(GROUPS):
        row = score["IT2a"]["groups"][key]
        strict = score["IT2a"]["section_hand_not_deciding"][key]
        other = score["GC2a"]["groups"][key]
        cells = sum(1 for c in score["IT2a"]["cells"] if key == "all" or key == f"pair {c['pair']}")
        if key.startswith("language"):
            cells = json.loads((OUT / "cells_IT2a.json").read_text())["cells_per_group"][key]
        q99 = ymap(row["null_q99"])
        svg.line(xmap(k + 0.2), q99, xmap(k + 0.8), q99, INK, 2)
        for shape, centre, color, value, name in (("diamond", k + 0.38, DECIDING, row, "IT2a"),
                                                  ("circle", k + 0.55, STRICT, strict, "IT2a section and hand"),
                                                  ("square", k + 0.72, OTHER, other, "GC2a")):
            marker(svg, shape, xmap(centre), ymap(value["observed"]), color,
                   f"{label}, {name}: {value['observed']:.3f}, p {value['p']:.4f}")
        svg.text(xmap(k + 0.5), y + h - 26, label, size=12, fill=INK, anchor="middle")
        svg.text(xmap(k + 0.5), y + h - 10, f"{row['observed']:.2f} ({cells} cells)", size=10, anchor="middle",
                 tabular=True)
        print(f"{label:<12} {cells:>5}  {row['null_q99']:.3f}     {row['observed']:.3f}   "
              f"{strict['observed']:.3f}         {other['observed']:.3f}")
    for i, value in enumerate(control["draws"]):
        marker(svg, "circle", xmap(0.14 + (i % 3) * 0.04), ymap(value), PLANTED, f"planted copy {i}: {value:.3f}")
    top = score["IT2a"]["groups"]["all"]["observed"]
    callout(svg, xmap(0.38), ymap(top), "above all 20 planted copies", dx=30, dy=-96)
    better_hint(svg, x, y, w, h, "right", label="more lean")
    height = footnote(svg, ["t1663.py at b1568fd8", "IT2a 2a, GC2a 2a"], host_specs(), [], y + h + 34,
                      "https://github.com/nmoinvaz/voynich-log")
    (OUT / "score.svg").write_text(svg.finish(height), encoding="utf-8")


if __name__ == "__main__":
    main()
