"""Graph of GC2a's pooled Q against its shuffle null, with the planted control copies."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_graphs import (INK, INK_SOFT, SERIES, SURFACE, Svg, axes, better_hint, callout,  # noqa: E402
                         caption, footnote, host_specs, legend, marker, nice_ticks)

OUT = Path(__file__).resolve().parents[1] / "results" / "t1633"
NULL, PLANTED, SEEN = SERIES[9], SERIES[0], SERIES[1]
WIDTH = 2


def main():
    score = json.loads((OUT / "score.json").read_text())
    control = json.loads((OUT / "control.json").read_text())
    gc = score["GC2a"]
    planted = [d["Q"] for d in control["arms"]["planted"]["draws"]]
    counts = [sum(gc["null_counts"][i:i + WIDTH]) for i in range(0, len(gc["null_counts"]), WIDTH)]
    right = 10 * (int(max(gc["Q"], gc["null"]["max"], *planted) / 10) + 1)
    top = nice_ticks(0, max(counts) * 1.3)[-1]

    svg = Svg(880)
    caption(svg, 16, 22, f"T1633: pooled drift of 12 glyph classes in GC2a ({score['verdict']})",
            f"Q = sum of z squared over the classes. Observed {gc['Q']:.1f}, p {gc['p']:.4f} from "
            f"{control['shuffles']:,} within-line shuffles.")
    legend(svg, 846, 62, [("shuffle null", NULL), ("planted copies (D = ±.03)", PLANTED), ("manuscript", SEEN)])
    x, y, w, h = 84, 80, 700, 320
    xmap, ymap = axes(svg, x, y, w, h, (0, right), (0, top), "Q (sum of squared z)",
                      f"shuffles per bin of {WIDTH}", xfmt=lambda v: f"{v:.0f}", yfmt=lambda v: f"{v:.0f}")
    print("Q_from  Q_to  shuffles")
    for k, count in enumerate(counts):
        if not count:
            continue
        x0, x1 = xmap(k * WIDTH), xmap((k + 1) * WIDTH)
        svg.add(f'<rect x="{x0:.1f}" y="{ymap(count):.1f}" width="{x1 - x0 - 1:.1f}" '
                f'height="{ymap(0) - ymap(count):.1f}" fill="{NULL}" stroke="{SURFACE}" stroke-width="0">'
                f'<title>Q {k * WIDTH} to {(k + 1) * WIDTH}: {count} shuffles</title></rect>')
        print(f"{k * WIDTH:>6} {(k + 1) * WIDTH:>5}  {count:>8}")
    cut = gc["null"]["q99"]
    svg.line(xmap(cut), y + 70, xmap(cut), y + h, INK_SOFT, 1)
    svg.text(xmap(cut) + 4, y + 82, f"p .01 at {cut:.1f}", size=11, fill=INK)
    for k, q in enumerate(planted):
        marker(svg, "diamond", xmap(q), y + 30 + 7 * (k % 3), PLANTED, f"planted copy {k}: Q {q:.1f}")
    svg.line(xmap(gc["Q"]), y + 110, xmap(gc["Q"]), y + h, SEEN, 3)
    marker(svg, "circle", xmap(gc["Q"]), y + 110, SEEN, f"manuscript: Q {gc['Q']:.2f}")
    callout(svg, xmap(gc["Q"]), y + 110, f"manuscript {gc['Q']:.1f}", dx=28, dy=26)
    print(f"observed Q {gc['Q']:.2f}, p {gc['p']:.4f}, p .01 cut {cut:.2f}")
    print("planted Q " + " ".join(f"{q:.1f}" for q in sorted(planted)))
    better_hint(svg, x, y, w, h, "axis", label="drift")
    height = footnote(svg, ["t1633.py at 3237b134", "GC2a 2a"], host_specs(), [], y + h + 34,
                      "https://github.com/nmoinvaz/voynich-log")
    (OUT / "q_null.svg").write_text(svg.finish(height), encoding="utf-8")


if __name__ == "__main__":
    main()
