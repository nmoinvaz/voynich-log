"""Graph of the T1680 score: the mean correlation of page leans against its null and the planted copies."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_graphs import (GRID, INK, SERIES, SURFACE, Svg, axes, better_hint, callout, caption,  # noqa: E402
                         footnote, host_specs, legend, marker)

OUT = Path(__file__).resolve().parents[1] / "results" / "t1680"
NULL, SEEN, PLANTED, OTHER = SERIES[-1], SERIES[0], SERIES[2], SERIES[1]


def load(path):
    return json.loads((OUT / path).read_text())


def main():
    result = {f: load(f"result_{f}.json") for f in ("IT2a", "ZL3b")}
    count = load("count_order/result_IT2a.json")
    planted = load("forecast_IT2a.json")
    null = result["IT2a"]["null_histogram"]
    mean = result["IT2a"]["all"]["mean"]
    svg = Svg(780)
    caption(svg, 16, 22, "T1680: no link between a page's sh, qo and k leans",
            "Mean of the three page-score correlations, IT2a, against 10,000 page-label permutations. A shared word counts in one pair.")
    legend(svg, 764, 58, [("permutation null", NULL), ("observed IT2a (deciding)", SEEN),
                          ("observed ZL3b", OTHER), ("planted shared lean, SD .6", PLANTED)])
    x, y, w, h = 76, 76, 604, 300
    top = 100 * (max(null["counts"]) // 100 + 1)
    xmap, ymap = axes(svg, x, y, w, h, (-0.5, 1.0), (0, top), "mean Pearson r of page scores",
                      "permutations per bin (of 10,000)", xfmt=lambda v: f"{v:g}", yfmt=lambda v: f"{v:g}")
    for i, n in enumerate(null["counts"]):
        low = null["low"] + i * null["width"]
        left, right = xmap(low), xmap(low + null["width"])
        if n:
            svg.add(f'<rect x="{left:.1f}" y="{ymap(n):.1f}" width="{right - left - 1:.1f}" '
                    f'height="{y + h - ymap(n):.1f}" fill="{NULL}"><title>r {low:.3f} to '
                    f'{low + null["width"]:.3f}: {n}</title></rect>')
    q99 = xmap(mean["null_q99"])
    svg.line(q99, y + 60, q99, y + h, INK, 1)
    svg.text(q99 + 4, y + 72, f"null 99th percentile {mean['null_q99']:.2f}", size=10, fill=INK)
    seen = xmap(mean["r"])
    svg.line(seen, y + 8, seen, y + h, SEEN, 2)
    other = result["ZL3b"]["all"]["mean"]
    marker(svg, "square", xmap(other["r"]), y + 30, OTHER, f"ZL3b {other['r']:.3f}, p {other['p']:.3f}")
    marker(svg, "diamond", seen, y + 8, SEEN, f"IT2a {mean['r']:.3f}, p {mean['p']:.3f}")
    callout(svg, seen, y + 8, f"observed {mean['r']:.3f}, p {mean['p']:.2f}", dx=-60, dy=36)
    low, mid, high = (xmap(planted[k]) for k in ("mean_r_min", "mean_r_median", "mean_r_max"))
    line_y = y + 150
    svg.line(low, line_y, high, line_y, PLANTED, 4)
    for value, name in ((planted["mean_r_min"], "lowest"), (planted["mean_r_median"], "median"),
                        (planted["mean_r_max"], "highest")):
        marker(svg, "circle", xmap(value), line_y, PLANTED, f"{name} of 1,000 planted copies: {value:.3f}")
    svg.text(mid, line_y - 14, f"1,000 planted copies, {planted['p_below_01']} at p below .01",
             size=11, fill=INK, anchor="middle")
    svg.text(mid, line_y + 22, f"median {planted['mean_r_median']:.2f}, range {planted['mean_r_min']:.2f} "
             f"to {planted['mean_r_max']:.2f}", size=10, anchor="middle", tabular=True)
    better_hint(svg, x, y, w, h, "axis", label="more shared")
    height = footnote(svg, ["t1680.py at 0b0efd60", "IT2a 2a, ZL3b 3b"], host_specs(), [], y + h + 34,
                      "https://github.com/nmoinvaz/voynich-log")
    (OUT / "result.svg").write_text(svg.finish(height), encoding="utf-8")

    print(f"{'reading':<22}{'ch o':>8}{'ch t':>8}{'o t':>8}{'mean':>8}{'p':>8}")
    for name, got in (("IT2a named order", result["IT2a"]), ("ZL3b named order", result["ZL3b"]),
                      ("IT2a count order", count)):
        row = got["all"]
        print(f"{name:<22}" + "".join(f"{row[k]['r']:>8.3f}" for k in ("ch o", "ch t", "o t", "mean"))
              + f"{row['mean']['p']:>8.3f}")
    print(f"planted IT2a: min {planted['mean_r_min']:.3f} median {planted['mean_r_median']:.3f} "
          f"max {planted['mean_r_max']:.3f}; null q99 {mean['null_q99']:.3f}")


if __name__ == "__main__":
    main()
