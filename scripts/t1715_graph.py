"""Graph of T1715's power gate: planted copies with p < .01 by the chain's lag-1 correlation."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_graphs import (INK, SERIES, Svg, axes, better_hint, callout, caption, footnote,  # noqa: E402
                         host_specs, legend, marker)

OUT = Path(__file__).resolve().parents[1] / "results" / "t1715"
FILES = (("IT2a", "IT2a (deciding)", SERIES[0], "circle"), ("GC2a", "GC2a (exploratory)", SERIES[-1], "square"))


def load(name):
    return json.loads((OUT / name).read_text(encoding="utf-8"))


def main():
    svg = Svg(720)
    caption(svg, 16, 22, "T1715: no lag-1 correlation gives the test enough power",
            "Share of 200 planted copies with p < .01, by the lag-1 of the planted chain. The gate needs 97%.")
    legend(svg, 690, 58, [(label, color) for _, label, color, _ in FILES])
    x, y, w, h = 70, 70, 600, 300
    xmap, ymap = axes(svg, x, y, w, h, (0.0, 1.0), (0, 100), "lag-1 correlation of the planted paragraph chain",
                      "planted copies with p < .01 (%)", xfmt=lambda v: f"{v:.1f}", yfmt=lambda v: f"{v:g}")
    svg.line(x, ymap(97), x + w, ymap(97), INK, 1.5)
    svg.text(x + 6, ymap(97) + 14, "bar: 97%", size=11, fill=INK)
    print("file  lag-1  p<.01 of 200  share")
    for name, label, color, shape in FILES:
        steps = load(f"search_{name}.json")["steps"]
        points = [(s["phi"], 100 * s["search"]["p_below_01"] / s["search"]["copies"], s["search"]) for s in steps]
        for (a, va, _), (b, vb, _) in zip(points, points[1:]):
            svg.line(xmap(a), ymap(va), xmap(b), ymap(vb), color, 2)
        for phi, share, got in points:
            marker(svg, shape, xmap(phi), ymap(share), color,
                   f"{label}, lag-1 {phi:g}: {got['p_below_01']} of {got['copies']}")
            print(f"{name}  {phi:<5g}  {got['p_below_01']:>12}  {share:.1f}%")
    fixed = load("forecast_IT2a.json")["run_on"]
    at_half = next(s for s in load("search_IT2a.json")["steps"] if s["phi"] == 0.5)["search"]
    callout(svg, xmap(0.5), ymap(100 * at_half["p_below_01"] / at_half["copies"]),
            f"fixed plant .5: {fixed['p_below_01']} of 1,000", dx=-40, dy=-70)
    name, step = max(((n, s) for n, *_ in FILES for s in load(f"search_{n}.json")["steps"]),
                     key=lambda pair: pair[1]["search"]["p_below_01"])
    best = 100 * step["search"]["p_below_01"] / step["search"]["copies"]
    callout(svg, xmap(step["phi"]), ymap(best), f"best: {best:g}% ({name}, {step['phi']:g})", dx=20, dy=-50)
    better_hint(svg, x, y, w, h, "right", label="more power")
    height = footnote(svg, ["scripts/t1715_run.py, plan 0138b054", "IT2a-n and GC2a-n IVTFF"], host_specs(), [],
                      y + h + 34, "https://github.com/nmoinvaz/voynich-log")
    (OUT / "power.svg").write_text(svg.finish(height), encoding="utf-8")


if __name__ == "__main__":
    main()
