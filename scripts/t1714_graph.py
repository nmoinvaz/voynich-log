"""Graph of the T1714 power forecast: copies that pass against the planted lag-1 correlation."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_graphs import (INK, INK_SOFT, SERIES, Svg, axes, better_hint, callout, caption,  # noqa: E402
                         footnote, host_specs, legend, marker)

OUT = Path(__file__).resolve().parents[1] / "results" / "t1714"
FILES = (("IT2a", "IT2a (deciding)", SERIES[0], "diamond"), ("GC2a", "GC2a (exploratory)", SERIES[-1], "square"))


def load(name):
    return json.loads((OUT / name).read_text())


def points(name):
    """(lag-1, copies passing, copies, median planted r(1)), one per lag, the larger run kept."""
    forecast = load(f"forecast_{name}.json")
    runs = [(forecast["lag1"], forecast["run_on"])]
    runs += [(step["lag1"], step.get("confirm", step["search"])) for step in load(f"search_{name}.json")["steps"]]
    return sorted((lag1, row["p_below_01"], row["copies"], row["r_median"]["1"]) for lag1, row in runs)


def main():
    found = {name: points(name) for name, *_ in FILES}
    need = {name: load(f"search_{name}.json")["lag1_for_97_percent"] for name, *_ in FILES}
    lags = [p[0] for rows in found.values() for p in rows]
    svg = Svg(780)
    caption(svg, 16, 22, "T1714: the test is too weak at the lag T1701 measured",
            "Planted copies whose page lean follows a chain down the current order: share with p < .01 for "
            "r(2) minus r(far).")
    svg.text(16, 52, "Dashed line: the 97% the forecast had to reach. "
             "The point at .459 and the last two of each line have 1,000 copies, the rest 200.", size=10)
    legend(svg, 764, 74, [(label, color) for _, label, color, _ in FILES])
    x, y, w, h = 70, 84, 590, 320
    left, right = .44, max(lags) + .02
    xmap, ymap = axes(svg, x, y, w, h, (left, right), (0, 100), "planted lag-1 correlation",
                      "copies with p < .01 (%)", xfmt=lambda v: f"{v:.2f}", yfmt=lambda v: f"{v:g}")
    svg.add(f'<line x1="{x}" y1="{ymap(97):.1f}" x2="{x + w}" y2="{ymap(97):.1f}" stroke="{INK_SOFT}" '
            'stroke-width="1" stroke-dasharray="6 4"/>')
    print("file   lag-1  passed  copies  share%  planted r(1)")
    for name, _, color, shape in FILES:
        rows = found[name]
        path = " ".join(f"{xmap(lag1):.1f},{ymap(100 * passed / n):.1f}" for lag1, passed, n, _ in rows)
        svg.add(f'<polyline points="{path}" fill="none" stroke="{color}" stroke-width="2"/>')
        for lag1, passed, n, r1 in rows:
            marker(svg, shape, xmap(lag1), ymap(100 * passed / n), color,
                   f"{name}, lag-1 {lag1:.3f}: {passed} of {n}, median planted r(1) {r1:.3f}")
            print(f"{name:<6} {lag1:.3f}  {passed:>6}  {n:>6}  {100 * passed / n:>6.1f}  {r1:.3f}")
    first = found["IT2a"][0]
    callout(svg, xmap(first[0]), ymap(100 * first[1] / first[2]),
            f"T1701's r, .459: {100 * first[1] / first[2]:.0f}%", dx=80, dy=30)
    if need["IT2a"] is not None:
        at = next(p for p in found["IT2a"] if p[0] == need["IT2a"])
        callout(svg, xmap(at[0]), ymap(100 * at[1] / at[2]), f"IT2a reaches 97% at lag-1 {at[0]:.2f}",
                dx=-90, dy=140)
    better_hint(svg, x, y, w, h, "axis", label="stronger drift")
    height = footnote(svg, ["t1714_run.py", "IVTFF IT2a and GC2a"], host_specs(),
                      ["Planted copies only: no r(d) of the manuscript was computed"],
                      y + h + 44, "https://github.com/nmoinvaz/voynich-log")
    (OUT / "power.svg").write_text(svg.finish(height), encoding="utf-8")


if __name__ == "__main__":
    main()
