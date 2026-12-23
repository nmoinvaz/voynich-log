"""Graph of the T1650 power forecast: share of planted +.10 copies expected to exclude 0, per reading."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_graphs import (INK, SERIES, Svg, axes, better_hint, callout, caption, footnote,  # noqa: E402
                         host_specs, legend, marker)

OUT = Path(__file__).resolve().parents[1] / "results" / "t1650"
ROWS = ((None, "the rule (IT2a decides)"),
        ("floor of 5 twin pairs ignored", "floor of 5 ignored"),
        ("twins listed with first lines on", "twins from all lines"),
        ("first lines kept", "first lines kept"),
        ("first lines kept, floor ignored", "first lines kept, no floor"),
        ("T1642's twin lists, not re-listed in A", "T1642's twin lists"))
ARMS = (("IT2a", "IT2a (deciding)", SERIES[0], "circle"), ("GC2a", "GC2a (exploratory)", SERIES[1], "square"))


def main():
    data = json.loads((OUT / "forecast.json").read_text())
    svg = Svg(820)
    caption(svg, 16, 22, "T1650: Currier A is too small to test a +.10 build-up",
            "Forecast share of planted copies whose 95% interval excludes 0, from type counts.")
    legend(svg, 804, 62, [(name, color) for _, name, color, _ in ARMS])
    x, y, w, h = 190, 78, 574, 312
    xmap, ymap = axes(svg, x, y, w, h, (0, 1), (0, len(ROWS)), "share of copies excluding 0 (%)", "reading of the sample",
                      xfmt=lambda v: f"{v * 100:.0f}", yfmt=lambda v: "")
    bar = data["power_bar"]
    svg.line(xmap(bar), y, xmap(bar), y + h, INK)
    svg.text(xmap(bar) - 6, y + 14, f"bar {bar:.0%}", size=11, anchor="end")
    print("reading                             sample  share")
    for i, (key, label) in enumerate(ROWS):
        centre = ymap(len(ROWS) - 0.5 - i)
        svg.text(x - 8, centre + 4, label, size=11, fill=INK, anchor="end")
        for j, (sample, name, color, shape) in enumerate(ARMS):
            row = data["samples"][sample] if key is None else data["readings"][sample][key]
            py = centre + (j - 0.5) * 16
            svg.line(xmap(0), py, xmap(row["power"]), py, color, 2)
            marker(svg, shape, xmap(row["power"]), py, color,
                   f"{label}, {name}: {row['power']:.1%}, SE {row['se']:.4f}, {row['rows']:,} twin rows")
            svg.text(xmap(row["power"]) + 10, py + 4, f"{row['power']:.0%}", size=10, tabular=True)
            print(f"{label:<35} {sample}    {row['power']:.1%}")
    rule = data["samples"]["IT2a"]
    callout(svg, xmap(rule["power"]), ymap(len(ROWS) - 0.5) - 8,
            f"{rule['rows']:,} twin rows of {rule['rows_needed']:,} needed", dx=60, dy=-4)
    better_hint(svg, x, y, w, h, "axis", label="power")
    height = footnote(svg, ["t1650_main.py at 8099faa7", "IT2a 2a, GC2a 2a"], host_specs(), [], y + h + 40,
                      "https://github.com/nmoinvaz/voynich-log")
    (OUT / "power.svg").write_text(svg.finish(height), encoding="utf-8")


if __name__ == "__main__":
    main()
