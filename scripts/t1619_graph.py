"""Graph of the T1619 control: planted copies each class passes, against the bar of 18."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_graphs import (INK, SERIES, Svg, axes, better_hint, callout, caption, footnote,  # noqa: E402
                         host_specs, legend, marker)

OUT = Path(__file__).resolve().parents[1] / "results" / "t1619"
DECIDING, WRITTEN = SERIES[0], SERIES[1]


def main():
    control = json.loads((OUT / "control.json").read_text())["classes"]
    null = json.loads((OUT / "null.json").read_text())
    keys = list(control)

    svg = Svg(880)
    caption(svg, 16, 22, "T1619: no class sees a planted D of +.03 often enough (control-failed)",
            "Planted copies of GC2a that pass, of 20. Bar: 18. No GC2a D was computed for any class.")
    legend(svg, 846, 62, [("deciding: Holm step, 10,000 shuffles", DECIDING),
                          ("as written: T1607 rule, 1,000 shuffles", WRITTEN)])
    x, y, w, h = 84, 80, 764, 320
    xmap, ymap = axes(svg, x, y, w, h, (0, len(keys)), (0, 21), "substitution class X/Y  (top row: |D| needed to pass)",
                      "planted copies passing (of 20)", xfmt=lambda v: "", yfmt=lambda v: f"{v:.0f}")
    svg.line(x, ymap(18), x + w, ymap(18), INK, 2)
    svg.text(x + 4, ymap(18) - 6, "bar: 18", size=11, fill=INK)
    print("class   deciding  as_written  needed_D")
    for k, key in enumerate(keys):
        row = control[key]
        strict, loose = row["planted"]["passes"], row["planted"]["three_part"]
        for dx, count, color, label in ((0.36, strict, DECIDING, "deciding"), (0.64, loose, WRITTEN, "as written")):
            marker(svg, "circle" if dx < 0.5 else "square", xmap(k + dx), ymap(count), color,
                   f"{key} {label}: {count}/20 planted copies pass")
        svg.text(xmap(k + 0.5), y + h + 15, key, size=11, fill=INK, anchor="middle")
        svg.text(xmap(k + 0.5), y + 10, f"{null[key]['needed']:.3f}", size=10, anchor="middle", tabular=True)
        print(f"{key:<7} {strict:>8}  {loose:>10}  {null[key]['needed']:.4f}")
    k = keys.index("l/r")
    callout(svg, xmap(k + 0.36), ymap(control["l/r"]["planted"]["passes"]), "l/r comes closest", dx=-40, dy=-20)
    better_hint(svg, x, y, w, h, "inside", label="more power")
    height = footnote(svg, ["t1619.py at b62273c9", "GC2a 2a"], host_specs(), [], y + h + 34,
                      "https://github.com/nmoinvaz/voynich-log")
    (OUT / "control.svg").write_text(svg.finish(height), encoding="utf-8")


if __name__ == "__main__":
    main()
