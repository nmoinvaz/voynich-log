"""T1764: graph the power forecast against the planted lag-one value.

Usage: t1764_graph.py OUT
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g  # noqa: E402

REPO = "github.com/nmoinvaz/voynich-log"


def draw(out):
    bisect = json.loads((out / "bisect.json").read_text())
    points = {x["rho"]: x["below_alpha"] for x in bisect["tried"]}
    forecast = json.loads((out / "forecast.json").read_text())
    points[forecast["rho"]] = forecast["below_alpha"]
    need, found = bisect["need"], bisect["lag_one_for_need"]
    print("lag-one  copies with p below .01, of 1,000")
    for rho, n in sorted(points.items()):
        print(f"{rho:7.2f}  {n}")

    width, x, y, w, h = 720, 70, 70, 560, 280
    svg = g.Svg(width)
    g.caption(svg, 16, 22, "T1764: the planned lag-one is too weak for the 97% power bar",
              "Planted chains restarted at each change of writer, 1,000 copies per point")
    low = min(points.values())
    xmap, ymap = g.axes(svg, x, y, w, h, (0.4, 1.0), (min(850, low - 20), 1005),
                        "planted lag-one within a writer's run", "copies with p < .01 (of 1,000)",
                        xfmt=lambda v: f"{v:.1f}", yfmt=lambda v: f"{v:.0f}")
    svg.line(x, ymap(need), x + w, ymap(need), g.WARN, 1.5)
    svg.text(x + w - 6, ymap(need) - 6, f"bar: {need}", size=11, fill=g.INK, anchor="end")
    ordered = sorted(points.items())
    for (a, m), (b, n) in zip(ordered, ordered[1:]):
        svg.line(xmap(a), ymap(m), xmap(b), ymap(n), g.SERIES[0], 2)
    for rho, n in ordered:
        g.marker(svg, "circle", xmap(rho), ymap(n), g.SERIES[0], f"lag-one {rho:.2f}: {n} of 1,000")
    g.callout(svg, xmap(forecast["rho"]), ymap(forecast["below_alpha"]),
              f"planned .43: {forecast['below_alpha']}", dx=40, dy=14)
    if found is not None:
        g.callout(svg, xmap(found), ymap(points[found]), f"meets the bar at {found:.2f}".replace("0.", "."),
                  dx=30, dy=40)
    g.better_hint(svg, x, y, w, h, "right", label="more power")
    height = g.footnote(svg, ["scripts/t1764_carry.py, seed 17641"], g.host_specs(), [], y + h + 40, REPO)
    (out / "power.svg").write_text(svg.finish(height))


if __name__ == "__main__":
    draw(Path(sys.argv[1]))
