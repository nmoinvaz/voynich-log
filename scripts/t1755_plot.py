"""Draw results/t1755/t1755.svg: the forecast's power against the planted lean correlation."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import data_graphs as g  # noqa: E402

OUT = ROOT / "results" / "t1755"
WIDTH, LEFT, TOP, PLOT, HEIGHT, FROM, SHOWN = 720, 84, 72, 520, 300, 0.28, 0.5


def load(name):
    return json.loads((OUT / f"{name}.json").read_text(encoding="utf-8"))


def main():
    size, forecast, bisect = load("size"), load("forecast"), load("bisect")
    points = sorted(map(tuple, bisect["points"]))
    need = forecast["need"]

    svg = g.Svg(WIDTH)
    g.caption(svg, 16, 24, "Too little power for a shared page lean at correlation .3",
              f"Planted copies with p below .01, of 1,000. Size check, correlation 0: {size['below_alpha']}. "
              "Correlations .65 and 1.0 (both 1,000) are off the right edge.")
    x, y = g.axes(svg, LEFT, TOP, PLOT, HEIGHT, (FROM, SHOWN), (880, 1000),
                  "correlation of the two sets' planted page leans", "copies with p below .01",
                  xfmt=lambda v: f"{v:g}", yfmt=lambda v: f"{v:,.0f}")
    svg.line(LEFT, y(need), LEFT + PLOT, y(need), g.INK, 2)
    svg.text(LEFT + PLOT, y(need) + 16, f"bar: {need}", size=11, fill=g.INK, anchor="end")
    shown = [(r, n) for r, n in points if r <= SHOWN]
    svg.add('<polyline fill="none" stroke="{}" stroke-width="2" points="{}"/>'.format(
        g.SERIES[0], " ".join(f"{x(r):.1f},{y(n):.1f}" for r, n in shown)))
    print(f"{'rho':>8} {'copies':>6}")
    for r, n in points:
        print(f"{r:8.4f} {n:6}")
        if r <= SHOWN:
            g.marker(svg, "circle", x(r), y(n), g.SERIES[0], f"correlation {r:.4f}: {n} of 1,000")
    g.callout(svg, x(forecast["rho"]), y(forecast["below_alpha"]),
              f"{forecast['below_alpha']} at the fixed .3", dx=40, dy=26)
    reached = bisect["rho_reaching"]
    g.callout(svg, x(reached), y(dict(points)[reached]), f"reaches the bar at {reached:.2f}", dx=44, dy=52)
    g.better_hint(svg, LEFT, TOP, PLOT, HEIGHT, "right", label="power")
    total = g.footnote(svg, ["scripts/t1755.py, t1755_bisect.py", "counts only: no manuscript scored"],
                       g.host_specs(), [], TOP + HEIGHT + 34,
                       repo_url="https://github.com/nmoinvaz/voynich-log")
    (OUT / "t1755.svg").write_text(svg.finish(total), encoding="utf-8")


if __name__ == "__main__":
    main()
