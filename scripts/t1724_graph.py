"""Graph of T1724's page-effect arm: planted copies with p < .01 by the page lean's SD."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_graphs import (INK, SERIES, Svg, axes, better_hint, callout, caption, footnote,  # noqa: E402
                         host_specs, legend, marker)

OUT = Path(__file__).resolve().parents[1] / "results" / "t1724"
FILES = (("IT2a", "IT2a (deciding)", SERIES[0], "circle"), ("GC2a", "GC2a (exploratory)", SERIES[-1], "square"))


def load(name):
    return json.loads((OUT / name).read_text(encoding="utf-8"))


def points_of(name):
    """(SD, copies passing, copies) from the search under .6, its confirmation and the forecast."""
    out = []
    for step in load(f"below_{name}.json")["steps"]:
        got = step.get("confirm", step["search"])
        out.append((step["sd"], got["p_below_01_G_above_0"], got["copies"]))
    got = load(f"forecast_{name}.json")["page_effect"]
    out.append((.6, got["p_below_01_G_above_0"], got["copies"]))
    return out


def main():
    svg = Svg(720)
    drift = load("forecast_IT2a.json")["drift"]
    caption(svg, 16, 22, "T1724: a page lean is easy to see, but the drift arm missed its bar",
            f"Page-effect copies with p < .01. The run fails on the drift arm (not drawn): "
            f"{drift['p_above_05']} of 1,000 with p > .05, bar 950.")
    legend(svg, 690, 58, [(label, color) for _, label, color, _ in FILES])
    x, y, w, h = 70, 70, 600, 300
    xmap, ymap = axes(svg, x, y, w, h, (0.0, .65), (0, 100), "SD of the planted page lean (log-odds)",
                      "planted copies with p < .01 (%)", xfmt=lambda v: f"{v:.1f}", yfmt=lambda v: f"{v:g}")
    svg.line(x, ymap(97), x + w, ymap(97), INK, 1.5)
    svg.text(x + 6, ymap(97) - 6, "bar: 97%", size=11, fill=INK)
    print("file  SD    passed  copies  share")
    for name, label, color, shape in FILES:
        points = points_of(name)
        for (a, na, ca), (b, nb, cb) in zip(points, points[1:]):
            svg.line(xmap(a), ymap(100 * na / ca), xmap(b), ymap(100 * nb / cb), color, 2)
        for sd, passed, copies in points:
            marker(svg, shape, xmap(sd), ymap(100 * passed / copies), color,
                   f"{label}, SD {sd:g}: {passed} of {copies}")
            print(f"{name}  {sd:<5g} {passed:>6}  {copies:>6}  {100 * passed / copies:.1f}%")
    first = load("below_IT2a.json")["sd_for_97_percent"]
    passed = next(n / c for sd, n, c in points_of("IT2a") if sd == first)
    callout(svg, xmap(first), ymap(100 * passed), f"97% from SD {first:g}", dx=30, dy=60)
    callout(svg, xmap(.6), ymap(100), "planted at .6: 1,000 of 1,000", dx=-40, dy=110)
    better_hint(svg, x, y, w, h, "right", label="more power")
    height = footnote(svg, ["scripts/t1724_run.py, plan d5c3656a", "IT2a-n and GC2a-n IVTFF"], host_specs(), [],
                      y + h + 34, "https://github.com/nmoinvaz/voynich-log")
    (OUT / "power.svg").write_text(svg.finish(height), encoding="utf-8")


if __name__ == "__main__":
    main()
