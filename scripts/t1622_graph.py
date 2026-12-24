"""Graph of the T1622 control: each table's ch/sh margin over its null against its twin pair count."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_graphs import (INK, SERIES, Svg, axes, better_hint, callout, caption, footnote,  # noqa: E402
                         host_specs, legend, marker)

OUT = Path(__file__).resolve().parents[1] / "results" / "t1622"
ARMS = (("planted", "planted table (ch cells on the right)", SERIES[0], -0.12),
        ("shuffled", "same text shuffled within lines", SERIES[-1], 0.12))


def main():
    control = json.loads((OUT / "control.json").read_text())
    svg = Svg(780)
    caption(svg, 16, 22, "T1622 control failed: the planted drift is large, but twin pairs are too few",
            "ch/sh D minus the text's null 99th percentile, 20 planted tables. A pass needs D above it and 5 or more pairs.")
    legend(svg, 694, 62, [(label, color) for _, label, color, _ in ARMS])
    x, y, w, h = 84, 76, 610, 340
    xmap, ymap = axes(svg, x, y, w, h, (0, 7), (-0.2, 0.6), "ch / sh twin pairs in the generated text",
                      "D minus null 99th percentile (line fraction)",
                      xfmt=lambda v: f"{v:g}", yfmt=lambda v: f"{v:+.1f}" if v else "0")
    svg.line(xmap(0), ymap(0), xmap(7), ymap(0), INK, 1)
    svg.line(xmap(4.5), y, xmap(4.5), y + h, INK, 2)
    svg.text(xmap(4.5) + 6, y + h - 10, "5 pairs needed", size=11, fill=INK)
    print("table arm       twins  D        q99      margin   passes")
    for arm, label, color, shift in ARMS:
        seen = {}
        for k, r in enumerate(control[arm]):
            margin = r["D"] - r["q99"]
            near = seen.setdefault(r["twins"], [])
            step = sum(abs(margin - m) < 0.025 for m in near)
            near.append(margin)
            marker(svg, "circle", xmap(r["twins"] + shift + step * (-0.09 if shift < 0 else 0.09)), ymap(margin), color,
                   f"table {k}, {label}: D {r['D']:+.4f}, null q99 {r['q99']:+.4f}, {r['twins']} twin pairs, "
                   f"{'passes' if r['pass'] else 'does not pass'}")
            print(f"{k:<5} {arm:<9} {r['twins']:<6} {r['D']:+.4f}  {r['q99']:+.4f}  {margin:+.4f}  "
                  f"{'yes' if r['pass'] else 'no'}")
    callout(svg, xmap(4.88), ymap(control["planted"][14]["D"] - control["planted"][14]["q99"]),
            f"only {control['planted_passes']} of 20 pass (bar 18)", dx=30, dy=-60)
    better_hint(svg, x, y, w, h, "right", label="stronger drift")
    height = footnote(svg, ["t1622.py at b106fb9d", "GC2a 2a, Currier B"], host_specs(), [], y + h + 34,
                      "https://github.com/nmoinvaz/voynich-log")
    (OUT / "control.svg").write_text(svg.finish(height), encoding="utf-8")


if __name__ == "__main__":
    main()
