"""Graph of the T1711 forecast: the share of planted copies that beat the null, by planted shared shift."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_graphs import (INK, SERIES, Svg, axes, better_hint, callout, caption, footnote,  # noqa: E402
                         host_specs, legend, marker)

OUT = Path(__file__).resolve().parents[1] / "results" / "t1711"
FILES = (("IT2a", "IT2a (deciding)", SERIES[0], "circle"), ("GC2a", "GC2a (exploratory)", SERIES[1], "square"))


def powers(name):
    """[(shared shift, percent of copies above the null 99th percentile)]."""
    forecast = json.loads((OUT / f"forecast_{name}.json").read_text())
    rows = [(forecast["shared_shift"], forecast["planted"])] + [(g["shared_shift"], g) for g in forecast["grid"]]
    return [(shift, 100 * row["above_q99"] / row["copies"]) for shift, row in rows]


def main():
    got = {name: powers(name) for name, *_ in FILES}
    svg = Svg(780)
    caption(svg, 16, 22, "T1711: the planted shared shift of .4 is too small to see",
            "Planted copies above the null 99th percentile, 1,000 per point. Each pair also keeps its own .6 spread.")
    legend(svg, 764, 58, [(label, color) for _, label, color, _ in FILES])
    x, y, w, h = 76, 76, 604, 300
    xmap, ymap = axes(svg, x, y, w, h, (0.2, 2.2), (0, 100), "planted shared paragraph shift (log-odds)",
                      "copies that beat the null (%)", xfmt=lambda v: f"{v:g}", yfmt=lambda v: f"{v:g}")
    svg.line(x, ymap(97), x + w, ymap(97), INK, 1)
    svg.text(x + w - 4, ymap(97) + 14, "bar: 97%", size=10, fill=INK, anchor="end")
    for name, _, color, shape in FILES:
        for (s0, p0), (s1, p1) in zip(got[name], got[name][1:]):
            svg.line(xmap(s0), ymap(p0), xmap(s1), ymap(p1), color, 2)
        for shift, power in got[name]:
            marker(svg, shape, xmap(shift), ymap(power), color, f"{name}, shift {shift:g}: {power:.1f}%")
    shift, power = got["IT2a"][0]
    callout(svg, xmap(shift), ymap(power), f"planted {shift:g}: {power:.1f}%", dx=60, dy=20)
    shift, power = next((s, p) for s, p in got["IT2a"] if p >= 97)
    callout(svg, xmap(shift), ymap(power), f"IT2a first passes at {shift:g}", dx=40, dy=60)
    better_hint(svg, x, y, w, h, "right", label="power")
    height = footnote(svg, ["t1711.py at 340aeebf", "IT2a 2a", "GC2a"], host_specs(), [], y + h + 34,
                      "https://github.com/nmoinvaz/voynich-log")
    (OUT / "power.svg").write_text(svg.finish(height), encoding="utf-8")

    print(f"{'shift':>6}{'IT2a %':>9}{'GC2a %':>9}")
    for (shift, it), (_, gc) in zip(got["IT2a"], got["GC2a"]):
        print(f"{shift:>6g}{it:>9.1f}{gc:>9.1f}")


if __name__ == "__main__":
    main()
