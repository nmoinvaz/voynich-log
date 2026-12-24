"""Graph of the control: planted and unplanted copies of A against A's shuffle null."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_graphs import (INK, SERIES, Svg, axes, better_hint, callout, caption, footnote,  # noqa: E402
                         host_specs, legend, marker, nice_ticks)

OUT = Path(__file__).resolve().parents[1] / "results" / "t1635"
NULL, PLANTED, UNPLANTED = SERIES[9], SERIES[0], SERIES[1]


def main():
    control = json.loads((OUT / "control.json").read_text())
    power = json.loads((OUT / "power.json").read_text())
    arms, counts, cut = control["arms"], power["null_counts"], control["null"]["q99"]
    qs = {arm: [d["Q"] for d in arms[arm]["draws"]] for arm in arms}
    right = 5 * (int(max(control["null"]["max"], *qs["planted"]) / 5) + 1)
    top = nice_ticks(0, max(counts) * 1.6)[-1]

    svg = Svg(880)
    caption(svg, 16, 22, "T1635: the planted control misses its bar (control-failed)",
            f"GC2a Currier A, 3 classes. A drift of B's size passes p below .01 in {arms['planted']['passes']} of 20 "
            "copies; the bar is 18. A's own order is not scored.")
    legend(svg, 846, 62, [("shuffle null", NULL), ("planted copies", PLANTED), ("unplanted copies", UNPLANTED)])
    x, y, w, h = 84, 80, 700, 320
    xmap, ymap = axes(svg, x, y, w, h, (0, right), (0, top), "Q (sum of squared z)",
                      "shuffles per bin of 1", xfmt=lambda v: f"{v:.0f}", yfmt=lambda v: f"{v:.0f}")
    print("Q_from  shuffles")
    for k, count in enumerate(counts):
        if not count:
            continue
        x0, x1 = xmap(k), xmap(k + 1)
        svg.add(f'<rect x="{x0:.1f}" y="{ymap(count):.1f}" width="{x1 - x0 - 1:.1f}" '
                f'height="{ymap(0) - ymap(count):.1f}" fill="{NULL}">'
                f'<title>Q {k} to {k + 1}: {count} shuffles</title></rect>')
        print(f"{k:>6}  {count:>8}")
    svg.line(xmap(cut), y + 20, xmap(cut), y + h, INK, 1)
    svg.text(xmap(cut) + 4, y + 110, f"p .01 at {cut:.1f}", size=11, fill=INK)
    for arm, shape, color, base in (("planted", "diamond", PLANTED, 34), ("unplanted", "circle", UNPLANTED, 70)):
        for k, q in enumerate(qs[arm]):
            marker(svg, shape, xmap(q), y + base + 8 * (k % 3), color, f"{arm} copy {k}: Q {q:.1f}")
        print(f"{arm} Q " + " ".join(f"{q:.1f}" for q in sorted(qs[arm])))
    low = min(qs["planted"])
    callout(svg, xmap(low), y + 34 + 8 * (qs["planted"].index(low) % 3),
            f"{20 - arms['planted']['passes']} planted copies left of the cut", dx=70, dy=130)
    better_hint(svg, x, y, w, h, "axis", label="drift")
    height = footnote(svg, ["t1635.py at 78d5f512", "GC2a 2a"], host_specs(), [], y + h + 34,
                      "https://github.com/nmoinvaz/voynich-log")
    (OUT / "control.svg").write_text(svg.finish(height), encoding="utf-8")


if __name__ == "__main__":
    main()
