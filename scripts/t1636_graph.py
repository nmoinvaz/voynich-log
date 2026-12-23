"""Graph of the T1636 control: the mean E and interval of every planted copy."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_graphs import (INK, INK_SOFT, SERIES, Svg, axes, better_hint, callout, caption,  # noqa: E402
                         footnote, host_specs, legend, marker)

OUT = Path(__file__).resolve().parents[1] / "results" / "t1636"
ARMS = (("trend", "trend copy (no break planted)", SERIES[-1], -0.18),
        ("mean", "mean copy (break planted)", SERIES[0], 0.18))


def main():
    control = json.loads((OUT / "control.json").read_text())
    h_bar = control["half_rise"]
    svg = Svg(780)
    caption(svg, 16, 22, "T1636: the planted last-word break is missed in 5 of 20 copies",
            "Mean E over the three pairs, with its 95% line-bootstrap interval. Bar: 18 of 20 planted intervals "
            "exclude 0.")
    legend(svg, 730, 62, [(label, color) for _, label, color, _ in ARMS])
    x, y, w, h = 84, 76, 640, 340
    xmap, ymap = axes(svg, x, y, w, h, (0, 21), (-0.22, 0.12), "control copy (draw number)",
                      "E: last-word A share minus predicted (share)",
                      xfmt=lambda v: f"{v:.0f}" if 0 < v < 21 else "",
                      yfmt=lambda v: f"{v:+.2f}" if v else "0")
    svg.line(x, ymap(0), x + w, ymap(0), INK, 1.5)
    for edge in (-h_bar, h_bar):
        svg.add(f'<line x1="{x}" y1="{ymap(edge):.1f}" x2="{x + w}" y2="{ymap(edge):.1f}" stroke="{INK_SOFT}" '
                f'stroke-width="1" stroke-dasharray="5 4"/>')
    svg.text(x + 6, ymap(h_bar) - 5, f"refute bar, plus or minus {h_bar:.3f}", size=10)
    print("arm    draw  E        lo       hi       excludes_0")
    for arm, _, color, offset in ARMS:
        for k, draw in enumerate(control[arm]["draws"]):
            cell, px = draw["mean"], xmap(k + 1 + offset)
            svg.line(px, ymap(cell["lo"]), px, ymap(cell["hi"]), color, 2)
            marker(svg, "circle", px, ymap(cell["E"]), color,
                   f"{arm} copy {k + 1}: E {cell['E']:+.4f}, {cell['lo']:+.4f} to {cell['hi']:+.4f}")
            print(f"{arm:<6} {k + 1:>4}  {cell['E']:+.4f}  {cell['lo']:+.4f}  {cell['hi']:+.4f}  {cell['excludes_0']}")
    missed = [k for k, d in enumerate(control["mean"]["draws"]) if not d["mean"]["excludes_0"]]
    last = missed[-1]
    top = control["mean"]["draws"][last]["mean"]["hi"]
    callout(svg, xmap(last + 1.18), ymap(top), "a missed break: the interval reaches 0", dx=-40, dy=-70)
    better_hint(svg, x, y, w, h, "right", label="stronger break", reverse=True)
    height = footnote(svg, ["t1636_lastword.py at bdecef73", "GC2a 2a"], host_specs(), [], y + h + 34,
                      "https://github.com/nmoinvaz/voynich-log")
    (OUT / "control.svg").write_text(svg.finish(height), encoding="utf-8")


if __name__ == "__main__":
    main()
