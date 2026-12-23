"""Graph of the T1600 control: planted and unplanted D against each glyph pair's null."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_graphs import (INK, SERIES, Svg, axes, better_hint, callout, caption, footnote,  # noqa: E402
                         host_specs, legend, marker)

OUT = Path(__file__).resolve().parents[1] / "results" / "t1600"
PAIRS = (("ch", "ch / sh"), ("o", "o / qo"), ("t", "t / k"))
PLANTED, ZL, PLAIN = SERIES[0], SERIES[1], SERIES[-1]


def main():
    data = json.loads((OUT / "control.json").read_text())
    svg = Svg(760)
    caption(svg, 16, 22, "T1600 control: a plant of half the ZL3b effect does not reliably pass in GC2a",
            "20 planted and 20 unplanted within-line shuffled copies of GC2a. No observed GC2a value was computed.")
    legend(svg, 690, 62, [("unplanted copy", PLAIN), ("planted copy", PLANTED), ("ZL3b observed (exploratory)", ZL)])
    x, y, w, h = 84, 76, 606, 320
    xmap, ymap = axes(svg, x, y, w, h, (0, 3), (-0.04, 0.06), "glyph pair (A form / B form)",
                      "D: mid-line rightwardness, A minus B (line fraction)",
                      xfmt=lambda v: "", yfmt=lambda v: f"{v:+.2f}" if v else "0")
    print("pair  null_q99  target  zl3b_D  planted_pass  unplanted_pass")
    for k, (key, label) in enumerate(PAIRS):
        row = data[key]
        for arm, centre, color in (("unplanted", k + 0.28, PLAIN), ("planted", k + 0.58, PLANTED)):
            for i, draw in enumerate(row[arm]["draws"]):
                marker(svg, "circle", xmap(centre + ((i % 5) - 2) * 0.035), ymap(draw["D"]), color,
                       f"{label} {arm} copy {i}: D {draw['D']:+.4f}, {'passes' if draw['pass'] else 'does not pass'}")
        q99, target = ymap(row["q99"]), ymap(row["target"])
        svg.line(xmap(k + 0.12), q99, xmap(k + 0.74), q99, INK, 2)
        svg.line(xmap(k + 0.46), target, xmap(k + 0.74), target, PLANTED, 2)
        marker(svg, "diamond", xmap(k + 0.86), ymap(row["zl_D"]), ZL, f"{label} ZL3b observed D {row['zl_D']:+.4f}")
        svg.text(xmap(k + 0.5), y + h - 26, label, size=12, fill=INK, anchor="middle")
        svg.text(xmap(k + 0.5), y + h - 10,
                 f"pass: {row['planted']['passes']}/20 planted, {row['unplanted']['passes']}/20 unplanted",
                 size=10, anchor="middle", tabular=True)
        print(f"{label:<8} {row['q99']:+.4f} {row['target']:+.4f} {row['zl_D']:+.4f} "
              f"{row['planted']['passes']}/20 {row['unplanted']['passes']}/20")
    o = data["o"]
    callout(svg, xmap(1.14), ymap(o["q99"]), "null 99th percentile above the plant", dx=-4, dy=-86)
    better_hint(svg, x, y, w, h, "right", label="A further right")
    height = footnote(svg, ["scripts/t1600.py at 27611ce7", "GC2a 2a, ZL3b 3b", "long line: null 99th percentile",
                            "short blue line: planted size"],
                      host_specs(), [], y + h + 34, "https://github.com/nmoinvaz/voynich-log")
    (OUT / "control.svg").write_text(svg.finish(height), encoding="utf-8")


if __name__ == "__main__":
    main()
