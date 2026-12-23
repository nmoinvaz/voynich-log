"""Graph of T1637's control: Q/k of each planted and unplanted CREMMA copy against the reference."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_graphs import (INK, INK_SOFT, SERIES, Svg, axes, better_hint, callout, caption,  # noqa: E402
                         footnote, host_specs, legend, marker)

OUT = Path(__file__).resolve().parents[1] / "results" / "t1637"
ARMS = (("planted", SERIES[0], "circle"), ("unplanted", SERIES[9], "square"))


def main():
    control = json.loads((OUT / "control.json").read_text())
    forecast = json.loads((OUT / "forecast.json").read_text())
    bar, size = control["reference"], control["size"]
    reached = control["arms"]["planted"]["reached"]
    expected = forecast["at"][f"{size:.4f}"]["mean_Qk"]

    svg = Svg(880)
    caption(svg, 16, 22, "T1637: the planted control misses its bar (control-failed)",
            f"{reached} of 20 planted copies reach the Voynich's Q/k and the bar is 18. CREMMA lines, D = "
            f"±{size:.4f} per class, {len(control['classes'])} classes.")
    legend(svg, 846, 62, [("planted copies", SERIES[0]), ("unplanted copies", SERIES[9])])
    x, y, w, h = 84, 80, 700, 320
    xmap, ymap = axes(svg, x, y, w, h, (0.3, 100, "log"), (0, 21),
                      "Q/k (mean squared z per class, log scale)", "copies at or below (of 20)",
                      xfmt=lambda v: f"{v:g}", yfmt=lambda v: f"{v:.0f}")
    for value, label, dy in ((bar, f"GC2a reference {bar:.2f}", 14), (expected, f"forecast mean {expected:.2f}", 30)):
        svg.line(xmap(value), y, xmap(value), y + h, INK if value == bar else INK_SOFT, 2 if value == bar else 1)
        side = "end" if value == bar else "start"
        svg.text(xmap(value) + (-4 if side == "end" else 4), y + dy, label, size=11, fill=INK, anchor=side)
    print("arm        rank  Q/k")
    for arm, color, shape in ARMS:
        values = sorted(d["Qk"] for d in control["arms"][arm]["draws"])
        for rank, value in enumerate(values, 1):
            marker(svg, shape, xmap(value), ymap(rank), color, f"{arm}: Q/k {value:.2f}")
            print(f"{arm:<10} {rank:>4}  {value:.2f}")
        if arm == "planted":
            short = sum(v < bar for v in values)
            callout(svg, xmap(values[short - 1]), ymap(short), f"{short} copies fall short", dx=30, dy=20)
    better_hint(svg, x, y, w, h, "axis", label="drift")
    height = footnote(svg, ["t1637.py at c0f3e76f", "CREMMA-Medieval-LAT"], host_specs(), [], y + h + 34,
                      "https://github.com/nmoinvaz/voynich-log")
    (OUT / "control.svg").write_text(svg.finish(height), encoding="utf-8")


if __name__ == "__main__":
    main()
