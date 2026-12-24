"""Graph of T1735's power against the growth of the lean SD with legibility."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_graphs import (INK_SOFT, SERIES, Svg, axes, better_hint, callout, caption,  # noqa: E402
                         footnote, host_specs, legend, marker)

OUT = Path(__file__).resolve().parents[1] / "results" / "t1735"


def load(name):
    return json.loads((OUT / name).read_text(encoding="utf-8"))


def main():
    forecast, beyond = load("forecast.json"), load("beyond.json")
    planned = {forecast["sd_high"]: forecast["below_alpha"],
               **{float(k): v for k, v in forecast["top_sd_tried"].items()}}
    later = {float(k): v["below_alpha"] for k, v in beyond["growth_past_the_grid"].items()}
    points = sorted({**planned, **later}.items())
    need = forecast["need"]
    svg = Svg(720)
    x, y, w, h = 80, 84, 570, 260
    caption(svg, 16, 32, "T1735: no tested growth of the lean reaches 97% power",
            "Made-up copies with p < .01, of 1,000. Lean SD is .3 at the lowest uncertain share, "
            "the x value at the highest.")
    xmap, ymap = axes(svg, x, y, w, h, (0.8, 40, "log"), (0, 1000),
                      "lean SD at the highest uncertain share (log scale)", "copies with p < .01",
                      xfmt=lambda v: f"{v:g}", yfmt=lambda v: f"{v:,.0f}")
    svg.line(x, ymap(need), x + w, ymap(need), INK_SOFT, 1.5)
    svg.text(x + 6, ymap(need) - 6, f"bar: {need}", size=11)
    for (a, pa), (b, pb) in zip(points, points[1:]):
        svg.line(xmap(a), ymap(pa), xmap(b), ymap(pb), SERIES[0], 2)
    print("top SD  copies with p < .01  grid")
    for top, count in points:
        inside = top in planned
        marker(svg, "circle" if inside else "diamond", xmap(top), ymap(count),
               SERIES[0] if inside else SERIES[-1], f"top SD {top:g}: {count} of 1,000")
        print(f"{top:>6g}  {count:>19}  {'planned' if inside else 'post-hoc'}")
    callout(svg, xmap(forecast["sd_high"]), ymap(forecast["below_alpha"]),
            f"planned growth: {forecast['below_alpha']}", dx=34, dy=-34)
    top, most = max(points, key=lambda p: p[1])
    callout(svg, xmap(top), ymap(most), f"most: {most}", dx=-6, dy=52)
    better_hint(svg, x, y, w, h, "right", label="more power")
    legend(svg, 704, 72, [("planned grid", SERIES[0]), ("post-hoc, past the grid", SERIES[-1])])
    height = footnote(svg, ["scripts/t1735.py, plan 9f08385d", "IT2a-n and ZL3b-n IVTFF"],
                      host_specs(), [], y + h + 48, "https://github.com/nmoinvaz/voynich-log")
    (OUT / "power.svg").write_text(svg.finish(height), encoding="utf-8")


if __name__ == "__main__":
    main()
