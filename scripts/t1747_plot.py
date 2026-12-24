"""Draw results/t1747/power.svg from the committed forecast."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import data_graphs as g  # noqa: E402

OUT = ROOT / "results" / "t1747"
WIDTH, LEFT, TOP, PLOT, HEIGHT = 760, 70, 84, 640, 360
# label offset from the marker and its anchor, chosen to keep neighbors apart
LABELS = {"D1": (9, 4, "start"), "D4": (9, 0, "start"), "H1": (7, -7, "start"), "H3": (-9, 4, "end"),
          "H4": (7, 13, "start"), "H5": (-9, -3, "end"), "H7": (0, 26, "middle"), "H8": (4, -22, "start"),
          "H9": (-9, 10, "end"), "H11": (9, 4, "start"), "H12": (0, 26, "middle")}


def main():
    forecast = json.loads((OUT / "forecast.json").read_text(encoding="utf-8"))
    shown = sorted((k for k, v in forecast.items() if v["scored_pages"]), key=lambda k: (k[0], int(k[1:])))
    passed = [k for k in shown if forecast[k]["pass"]]
    svg = g.Svg(WIDTH)
    g.caption(svg, 16, 24, "Too few manuscripts have the pages to show a carry-over of r = .3",
              f"Planted copies with p below .01, by manuscript. {len(passed)} reach the bar; "
              "the rule needs 4, so no r was computed.")
    g.legend(svg, LEFT + PLOT, TOP - 12, (("reaches the bar", g.SERIES[0]), ("falls short", g.SERIES[-1])))
    x, y = g.axes(svg, LEFT, TOP, PLOT, HEIGHT, (0, 500), (0, 100), "consecutive scored page pairs",
                  "planted copies with p below .01 (%)", xfmt=lambda v: f"{v:g}", yfmt=lambda v: f"{v:g}")
    bar = y(forecast[shown[0]]["need"] / forecast[shown[0]]["copies"] * 100)
    svg.add(f'<line x1="{LEFT}" y1="{bar:.1f}" x2="{LEFT + PLOT}" y2="{bar:.1f}" stroke="{g.INK}" '
            f'stroke-dasharray="4 4"/>')
    svg.text(x(250), bar + 14, "bar: 97%", size=11, fill=g.INK, anchor="middle")
    print("manuscript  scored_pages  pairs  below_alpha  pass")
    for key in shown:
        row = forecast[key]
        share = 100 * row["below_alpha"] / row["copies"]
        cx, cy = x(row["consecutive_pairs"]), y(share)
        print(f"{key:10}  {row['scored_pages']:12}  {row['consecutive_pairs']:5}  {row['below_alpha']:11}  "
              f"{row['pass']}")
        g.marker(svg, "circle", cx, cy, g.SERIES[0] if row["pass"] else g.SERIES[-1],
                 f"{key}: {row['consecutive_pairs']} pairs, {share:.1f}%")
        dx, dy, anchor = LABELS.get(key, (0, 0, "start"))
        if key in LABELS:
            svg.text(cx + dx, cy + dy, key, size=11, fill=g.INK, anchor=anchor)
    near = forecast["H13"]
    g.callout(svg, x(near["consecutive_pairs"]), y(near["below_alpha"] / 10),
              f"H13: {near['below_alpha']} of 1,000, bar {near['need']}", dx=60, dy=62)
    g.better_hint(svg, LEFT, TOP, PLOT, HEIGHT, "inside", label="power")
    total = g.footnote(
        svg, ["scripts/t1747.py 10ae5342", "Herne and Berlin manuscripts"], g.host_specs(),
        ["the plant draws z itself, so pages with few tokens cost no power"], TOP + HEIGHT + 34,
        repo_url="https://github.com/nmoinvaz/voynich-log")
    (OUT / "power.svg").write_text(svg.finish(total), encoding="utf-8")


if __name__ == "__main__":
    main()
