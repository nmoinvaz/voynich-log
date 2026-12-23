"""Graph of T1705's power gate: planted copies above the null 99th percentile by plant size."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_graphs import (INK, SERIES, Svg, axes, better_hint, callout, caption, footnote,  # noqa: E402
                         host_specs, legend, marker)

OUT = Path(__file__).resolve().parents[1] / "results" / "t1705"
FILES = (("IT2a", "IT2a (deciding)", SERIES[0], "circle"), ("GC2a", "GC2a (exploratory)", SERIES[-1], "square"))


def load(name):
    return json.loads((OUT / name).read_text())


def main():
    svg = Svg(720)
    caption(svg, 16, 22, "T1705: the planted ±.6 lean clears the null in too few copies",
            "Planted copies, of 1,000, whose mean z² exceeds the null 99th percentile. The gate needs 970.")
    legend(svg, 690, 58, [(label, color) for _, label, color, _ in FILES])
    x, y, w, h = 80, 70, 590, 300
    xmap, ymap = axes(svg, x, y, w, h, (0.575, 0.775), (750, 1000), "plant per paragraph (± log-odds)",
                      "planted copies above the null 99th, of 1,000", xfmt=lambda v: f"{v:.2f}",
                      yfmt=lambda v: f"{v:g}")
    svg.line(x, ymap(970), x + w, ymap(970), INK, 1.5)
    svg.text(x + 6, ymap(970) - 5, "bar: 970", size=11, fill=INK)
    print("file  shift  above")
    for name, label, color, shape in FILES:
        forecast = load(f"forecast_{name}.json")
        points = [[0.6, forecast["above_q99"]]] + load(f"power_{name}.json")["tried"]
        for (a, va), (b, vb) in zip(points, points[1:]):
            svg.line(xmap(a), ymap(va), xmap(b), ymap(vb), color, 2)
        for shift, above in points:
            marker(svg, shape, xmap(shift), ymap(above), color, f"{label}, ±{shift:.2f}: {above} of 1,000")
            print(f"{name}  {shift:.2f}   {above}")
    first = load("forecast_IT2a.json")["above_q99"]
    callout(svg, xmap(0.6), ymap(first), f"the fixed plant: {first}", dx=40, dy=18)
    callout(svg, xmap(0.75), ymap(load("power_IT2a.json")["tried"][-1][1]), "IT2a passes at ±.75", dx=-30, dy=62)
    better_hint(svg, x, y, w, h, "right", label="more power")
    height = footnote(svg, ["t1705.py, plan 99cd5423", "IT2a-n and GC2a-n IVTFF"], host_specs(), [], y + h + 34,
                      "https://github.com/nmoinvaz/voynich-log")
    (OUT / "power.svg").write_text(svg.finish(height), encoding="utf-8")


if __name__ == "__main__":
    main()
