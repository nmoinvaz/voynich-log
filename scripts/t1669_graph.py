"""Graph of the T1669 score: each group's excess page lean with and without the neighbor keys, ZL3b."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_graphs import (INK, SERIES, Svg, axes, better_hint, callout, caption, footnote,  # noqa: E402
                         host_specs, legend, marker)

OUT = Path(__file__).resolve().parents[1] / "results" / "t1669"
GROUPS = (("all", "all cells"), ("pair ch", "ch / sh"), ("pair o", "o / qo"), ("pair t", "t / k"),
          ("language A", "Currier A"), ("language B", "Currier B"))
WITHOUT, WITH, ALONE, NULL = SERIES[1], SERIES[0], SERIES[2], SERIES[-1]


def main():
    score = json.loads((OUT / "score_ZL3b.json").read_text())
    calibration = json.loads((OUT / "calibration_ZL3b.json").read_text())
    svg = Svg(780)
    caption(svg, 16, 22, "T1669: the page lean survives with the neighboring glyphs held (ZL3b)",
            "Excess page lean, mean z² minus 1, on the same tokens and cells. 0 is what chance gives.")
    legend(svg, 748, 58, [("without neighbor keys", WITHOUT), ("with neighbor keys", WITH),
                          ("neighbors alone", ALONE)])
    x, y, w, h = 70, 70, 660, 340
    xmap, ymap = axes(svg, x, y, w, h, (0, 6), (0, 6), "group (x with keys / x without, cells)",
                      "excess mean z² (page lean)", xfmt=lambda v: "", yfmt=lambda v: f"{v:g}")
    print("group        cells  without   with  ratio  half_bar  keyed_null_q99  alone")
    for k, (key, label) in enumerate(GROUPS):
        row = score["variants"]["both"][key]
        alone = score["neighbors_alone"][key]["mean"] - 1
        half = row["excess_without"] / 2
        q99 = row["with_keys"]["null_q99"] - 1
        svg.line(xmap(k + 0.2), ymap(half), xmap(k + 0.8), ymap(half), INK, 2)
        svg.line(xmap(k + 0.2), ymap(q99), xmap(k + 0.8), ymap(q99), NULL, 2)
        for shape, centre, color, value, name in (
                ("diamond", k + 0.35, WITHOUT, row["excess_without"], "without neighbor keys"),
                ("circle", k + 0.52, WITH, row["excess"], "with neighbor keys"),
                ("square", k + 0.69, ALONE, alone, "neighbors alone")):
            marker(svg, shape, xmap(centre), ymap(value), color, f"{label}, {name}: {value:.3f}")
        svg.text(xmap(k + 0.5), y + 20, label, size=12, fill=INK, anchor="middle")
        svg.text(xmap(k + 0.5), y + 36, f"{row['ratio']:.2f}, {row['cells']} cells", size=10,
                 anchor="middle", tabular=True)
        print(f"{label:<12} {row['cells']:>5}  {row['excess_without']:7.3f} {row['excess']:6.3f}  {row['ratio']:.3f}  "
              f"{half:8.3f}  {q99:14.3f}  {alone:5.3f}")
    main_row = score["variants"]["both"]["all"]
    print(f"calibration x/x0: median {calibration['ratio_median']:.3f}, 5th to 95th "
          f"{calibration['ratio_q05']:.3f} to {calibration['ratio_q95']:.3f}")
    callout(svg, xmap(0.52), ymap(main_row["excess"]), f"{main_row['ratio']:.2f} of the excess kept",
            dx=14, dy=-72)
    svg.text(x + 8, y + 58, "gray line: null 99th percentile with keys. other line: the .5 bar.", size=10)
    better_hint(svg, x, y, w, h, "right", label="more lean")
    height = footnote(svg, ["t1669.py at 7b641eb8", "ZL3b 3b"], host_specs(), [], y + h + 34,
                      "https://github.com/nmoinvaz/voynich-log")
    (OUT / "score.svg").write_text(svg.finish(height), encoding="utf-8")


if __name__ == "__main__":
    main()
