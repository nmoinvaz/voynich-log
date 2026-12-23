"""Graph of T1659: b_c and b_g in GC2a, pooled, per glyph pair and by part."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_graphs import (INK, SERIES, Svg, axes, better_hint, callout, caption,  # noqa: E402
                         footnote, host_specs, legend, marker)

OUT = Path(__file__).resolve().parents[1] / "results" / "t1659"
SHOWN = (("c", "b_c (within the paragraph)", SERIES[0], "circle", -0.13),
         ("g", "b_g (down the page)", SERIES[1], "square", 0.13))
GROUPS = (("pooled", "all lines", "all", "pooled"), ("ch / sh", "all lines", "all", "ch"),
          ("o / qo", "all lines", "all", "o"), ("t / k", "all lines", "all", "t"),
          ("no first lines", "without first lines", "all", "pooled"),
          ("Currier A", "all lines", "Currier A", "pooled"), ("Currier B", "all lines", "Currier B", "pooled"))


def main():
    score = json.loads((OUT / "score.json").read_text())["GC2a"]
    svg = Svg(820)
    caption(svg, 16, 22, "T1659: the pooled build-up follows the paragraph, not the page",
            "GC2a slopes with 95% page-bootstrap intervals. Only the pooled, all-lines column decides.")
    legend(svg, 804, 62, [(name, color) for _, name, color, _, _ in SHOWN])
    x, y, w, h = 76, 86, 694, 330
    xmap, ymap = axes(svg, x, y, w, h, (-0.5, len(GROUPS) - 0.5), (-0.25, 0.35), "group",
                      "slope (change in A-form share)", xfmt=lambda v: "",
                      yfmt=lambda v: f"{v:+.1f}" if v else "0")
    svg.line(x, ymap(0), x + w, ymap(0), INK)
    svg.line(xmap(0.5), y, xmap(0.5), y + h, INK)
    print("group             b_c      c_low     c_high      b_g      g_low     g_high")
    for i, (label, lines, part, key) in enumerate(GROUPS):
        row = score[lines][part][key]
        svg.text(xmap(i), y + h + 15, label, size=11, anchor="middle")
        print(f"{label:<14} " + "  ".join(f"{row[k]:+.4f}" for k in
                                          ("b_c", "c_low", "c_high", "b_g", "g_low", "g_high")))
        for var, _, color, shape, shift in SHOWN:
            px = xmap(i + shift)
            svg.line(px, ymap(row[f"{var}_low"]), px, ymap(row[f"{var}_high"]), color, 2)
            marker(svg, shape, px, ymap(row[f"b_{var}"]), color,
                   f"{label}, b_{var} {row[f'b_{var}']:+.4f} ({row[f'{var}_low']:+.4f} to {row[f'{var}_high']:+.4f})")
    pooled, tk = score["all lines"]["all"]["pooled"], score["all lines"]["all"]["t"]
    callout(svg, xmap(-0.13), ymap(pooled["b_c"]), f"b_c {pooled['b_c']:+.3f}", dx=4, dy=-70)
    callout(svg, xmap(3.13), ymap(tk["b_g"]), "t / k falls", dx=26, dy=30)
    better_hint(svg, x, y, w, h, "right", label="build-up")
    height = footnote(svg, ["t1659.py on t1647.py", "GC2a-n"], host_specs(), [], y + h + 40,
                      "https://github.com/nmoinvaz/voynich-log")
    (OUT / "score.svg").write_text(svg.finish(height), encoding="utf-8")


if __name__ == "__main__":
    main()
