"""Graph of the T1620 control: each shuffled copy's S over its family's null 99th percentile."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_graphs import (INK, SERIES, Svg, axes, better_hint, callout, caption, footnote,  # noqa: E402
                         host_specs, legend, marker)

OUT = Path(__file__).resolve().parents[1] / "results" / "t1620"
FAMILIES = ("d", "f", "o", "p", "sh", "y")
OBSERVED, PLANTED, PLAIN = SERIES[0], SERIES[2], SERIES[-1]
FLOOR, TOP = 0.003, 25.0


def main():
    control = json.loads((OUT / "control.json").read_text())
    score = json.loads((OUT / "score.json").read_text())
    listed = json.loads((OUT / "families.json").read_text())["families"]
    svg = Svg(780)
    caption(svg, 16, 22, "T1620: only the d family can see a .03 shift",
            "20 planted and 20 unplanted shuffled copies per family. A copy passes above the line. Bar: 18 planted. Under .003 sits on the axis.")
    legend(svg, 700, 62, [("planted +.03 copy", PLANTED), ("unplanted copy", PLAIN),
                          ("GC2a observed, decidable only", OBSERVED)])
    x, y, w, h = 84, 76, 614, 350
    xmap, ymap = axes(svg, x, y, w, h, (0, len(FAMILIES)), (FLOOR, TOP, "log"),
                      "v101 family (EVA glyph it renders to)", "S / null 99th percentile (log scale)",
                      xfmt=lambda v: "", yfmt=lambda v: f"{v:g}")
    print("family  variants  planted  unplanted  observed/q99")
    for k, g in enumerate(FAMILIES):
        row = control[g]
        for arm, centre, color in (("unplanted", k + 0.28, PLAIN), ("planted", k + 0.60, PLANTED)):
            for i, value in enumerate(row[arm]["values"]):
                ratio = value / row["q99"]
                marker(svg, "circle", xmap(centre + ((i % 5) - 2) * 0.045), ymap(max(ratio, FLOOR)), color,
                       f"{g} {arm} copy {i}: {ratio:.3f} of q99")
        seen = None
        if g in score["tests"]:
            seen = score["tests"][g]["S"] / row["q99"]
            marker(svg, "diamond", xmap(k + 0.86), ymap(seen), OBSERVED,
                   f"{g} observed: {seen:.3f} of q99, p {score['tests'][g]['p']:.4f}")
        names = "/".join(listed[g]["codes"])
        svg.text(xmap(k + 0.5), y + 18, f"{g}: {names}", size=12, fill=INK, anchor="middle")
        svg.text(xmap(k + 0.5), y + 34, f"{row['planted']['passes']}/20 planted", size=10, anchor="middle",
                 tabular=True)
        print(f"{g:<6}  {names:<8}  {row['planted']['passes']:>2}/20    {row['unplanted']['passes']:>2}/20      "
              f"{'-' if seen is None else f'{seen:.3f}'}")
    svg.line(x, ymap(1), x + w, ymap(1), INK, 2)
    d = score["tests"]["d"]
    callout(svg, xmap(0.86), ymap(d["S"] / control["d"]["q99"]), f"d observed, p {d['p']:.3f} > .01", dx=34, dy=-58)
    better_hint(svg, x, y, w, h, "right", label="larger spread")
    height = footnote(svg, ["scripts/t1620.py at 8c2ebc00", "GC2a 2a (v101)"], host_specs(), [], y + h + 34,
                      "https://github.com/nmoinvaz/voynich-log")
    (OUT / "control.svg").write_text(svg.finish(height), encoding="utf-8")


if __name__ == "__main__":
    main()
