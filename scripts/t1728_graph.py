"""Graph of T1728's swap null for G = r(A, B) - r(B, C), with the observed G on each file."""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_graphs import (GRID, INK, SERIES, Svg, axes, better_hint, callout, caption, footnote,  # noqa: E402
                         host_specs, legend)

OUT = Path(__file__).resolve().parents[1] / "results" / "t1728"
FILES = (("IT2a", "deciding"), ("GC2a", "exploratory"))


def load(name):
    return json.loads((OUT / f"score_{name}.json").read_text(encoding="utf-8"))


def main():
    scores = {name: load(name) for name, _ in FILES}
    reach = max(max(abs(d["G"]), abs(d["null_histogram"]["low"]),
                    abs(d["null_histogram"]["low"] + 60 * d["null_histogram"]["width"])) for d in scores.values())
    reach = math.ceil(reach * 10) / 10
    top = math.ceil(max(max(d["null_histogram"]["counts"]) for d in scores.values()) / 100) * 100
    svg = Svg(720)
    print("file  pairs  r(A,B)  r(B,C)       G  null |G| q95     q99       p")
    y, w, h = 66, 540, 170
    for name, role in FILES:
        d = scores[name]
        caption(svg, 16, y - 44, f"T1728, {name} ({role}): p = {d['p']:.4f}",
                f"{d['pairs']} page pairs. r(top, bottom) {d['r_AB']:.3f}, r(bottom, next top) {d['r_BC']:.3f}. "
                "Dashed lines: 99th percentile of |G| under the swap.")
        x = 70
        xmap, ymap = axes(svg, x, y, w, h, (-reach, reach), (0, top), "G = r(A, B) - r(B, C)",
                          "swap draws (of 10,000)", xfmt=lambda v: f"{v:+.1f}" if v else "0", yfmt=lambda v: f"{v:g}")
        hist = d["null_histogram"]
        for k, count in enumerate(hist["counts"]):
            left = hist["low"] + k * hist["width"]
            x0, x1 = xmap(left), xmap(left + hist["width"])
            svg.add(f'<rect x="{x0:.1f}" y="{ymap(count):.1f}" width="{max(x1 - x0 - 1, .5):.1f}" '
                    f'height="{ymap(0) - ymap(count):.1f}" fill="{SERIES[-1]}">'
                    f'<title>G {left:+.3f} to {left + hist["width"]:+.3f}: {count} draws</title></rect>')
        for edge in (-d["null_abs_q99"], d["null_abs_q99"]):
            svg.add(f'<line x1="{xmap(edge):.1f}" y1="{y}" x2="{xmap(edge):.1f}" y2="{y + h}" '
                    f'stroke="{INK}" stroke-width="1" stroke-dasharray="4 3"/>')
        svg.line(xmap(d["G"]), y, xmap(d["G"]), y + h, SERIES[0], 3)
        callout(svg, xmap(d["G"]), y + 30, f"observed {d['G']:+.3f}", dx=36, dy=-12)
        better_hint(svg, x, y, w, h, "axis", label="page edge")
        print(f"{name}  {d['pairs']:>5}  {d['r_AB']:.4f}  {d['r_BC']:.4f}  {d['G']:+.4f}  "
              f"{d['null_abs_q95']:>12.4f}  {d['null_abs_q99']:.4f}  {d['p']:.4f}")
        y += h + 100
    legend(svg, 704, 14, [("swap null", SERIES[-1]), ("observed", SERIES[0])])
    height = footnote(svg, ["scripts/t1728_run.py, plan c1f46332", "IT2a-n and GC2a-n IVTFF"], host_specs(), [],
                      y - 46, "https://github.com/nmoinvaz/voynich-log")
    (OUT / "null.svg").write_text(svg.finish(height), encoding="utf-8")


if __name__ == "__main__":
    main()
