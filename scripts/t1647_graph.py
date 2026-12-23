"""Graph of the T1647 control: b_c and b_g recovered from each planted copy."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_graphs import (INK, INK_SOFT, SERIES, Svg, axes, better_hint, callout, caption,  # noqa: E402
                         footnote, host_specs, legend, marker)

OUT = Path(__file__).resolve().parents[1] / "results" / "t1647"
PLANT = 0.055
SHOWN = (("c", "b_c (within the paragraph)", SERIES[0], "circle", -0.17),
         ("g", "b_g (down the page)", SERIES[1], "square", 0.17))


def main():
    control = json.loads((OUT / "control.json").read_text())
    svg = Svg(820)
    caption(svg, 16, 22, "T1647: the control missed its bar, so the manuscript was not scored",
            "Slopes recovered from 20 shuffled copies per arm, +.055 planted in one variable. 95% intervals.")
    legend(svg, 804, 62, [(name, color) for _, name, color, _, _ in SHOWN])
    x, w, h = 76, 694, 220
    print("arm        copy      b_c      b_g  passes")
    for arm, title, y in (("planted_c", "planted in c", 86), ("planted_g", "planted in g", 372)):
        data = control["arms"][arm]
        planted = data["var"]
        xmap, ymap = axes(svg, x, y, w, h, (-0.6, 19.6), (-0.1, 0.14), "copy", "slope (change in A-form share)",
                          xfmt=lambda v: f"{v:.0f}", yfmt=lambda v: f"{v:+.2f}" if v else "0")
        svg.line(x, ymap(0), x + w, ymap(0), INK)
        svg.add(f'<line x1="{x}" y1="{ymap(PLANT):.1f}" x2="{x + w}" y2="{ymap(PLANT):.1f}" '
                f'stroke="{INK_SOFT}" stroke-dasharray="4 4"/>')
        svg.text(x + 6, y + 14, f"{title}: {data['passes']} of 20 pass, bar 18", size=12, fill=INK, weight="bold")
        for k, row in enumerate(data["draws"]):
            print(f"{arm:<10} {k:>4}  {row['b_c']:+.4f}  {row['b_g']:+.4f}  {row['passes']}")
            for var, _, color, shape, shift in SHOWN:
                px = xmap(k + shift)
                svg.line(px, ymap(row[f"{var}_low"]), px, ymap(row[f"{var}_high"]), color, 2)
                marker(svg, shape, px, ymap(row[f"b_{var}"]), color,
                       f"copy {k}, b_{var} {row[f'b_{var}']:+.4f} "
                       f"({row[f'{var}_low']:+.4f} to {row[f'{var}_high']:+.4f})")
        if arm == "planted_g":
            for k, row in enumerate(data["draws"]):
                if row["passes"]:
                    continue
                var = planted if not row["excludes_g"] else "c"
                label = "b_g reaches 0" if var == "g" else "b_c misses 0"
                shift = SHOWN[0][4] if var == "c" else SHOWN[1][4]
                callout(svg, xmap(k + shift), ymap(row[f"b_{var}"]), label, dx=18 if k < 16 else -90,
                        dy=(30 if k == 2 else 52) if var == "c" else 56)
        better_hint(svg, x, y, w, h, "right", label="build-up")
    svg.text(x + w, 66 + 14, "dashed line: the planted +.055", size=10, anchor="end")
    height = footnote(svg, ["t1647.py at 0f227a81", "GC2a 2a, shuffled and planted copies"], host_specs(), [],
                      372 + h + 40, "https://github.com/nmoinvaz/voynich-log")
    (OUT / "control.svg").write_text(svg.finish(height), encoding="utf-8")


if __name__ == "__main__":
    main()
