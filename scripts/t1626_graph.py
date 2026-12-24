"""Graph of the T1626 control: the clean-word ratio of each planted copy, with its interval."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_graphs import (INK, SERIES, Svg, axes, better_hint, callout, caption, footnote,  # noqa: E402
                         host_specs, legend, marker)

OUT = Path(__file__).resolve().parents[1] / "results" / "t1626"
PAIRS = (("ch", "ch / sh"), ("o", "o / qo"), ("t", "t / k"))
ARMS = (("shared", "all three readers faded (deciding)", SERIES[0], 0.30),
        ("zl_only", "only ZL3b faded", SERIES[1], 0.72))


def main():
    data = json.loads((OUT / "control.json").read_text())
    svg = Svg(900)
    caption(svg, 16, 22, "T1626 control: a planted fade never pulls the clean-word ratio reliably below 1",
            "Each bar is one of 20 planted copies: D on clean words over D on all words, with its 95% interval.")
    legend(svg, 690, 62, [(name, color) for _, name, color, _ in ARMS])
    x, y, w, h = 84, 100, 660, 340
    xmap, ymap = axes(svg, x, y, w, h, (0, 3), (0.3, 1.6), "glyph pair (A form / B form)",
                      "clean-word D / all-word D", xfmt=lambda v: "", yfmt=lambda v: f"{v:.1f}")
    svg.line(x, ymap(1), x + w, ymap(1), INK, 2)
    print("pair     arm      draws_below_1  mean_ratio")
    for k, (key, label) in enumerate(PAIRS):
        for arm, name, color, centre in ARMS:
            draws = [d["ratio"] for d in data[key][arm]]
            for i, r in enumerate(draws):
                px = xmap(k + centre + (i - 9.5) * 0.017)
                svg.line(px, ymap(r["low"]), px, ymap(r["high"]), color, 1.5)
                marker(svg, "circle", px, ymap(r["ratio"]), color,
                       f"{label}, {name}, copy {i}: ratio {r['ratio']:.3f} ({r['low']:.3f} to {r['high']:.3f})")
            below = sum(r["high"] < 1 for r in draws)
            svg.text(xmap(k + centre), y + h - 10, f"{below}/20 below 1", size=10, anchor="middle", tabular=True)
            print(f"{label:<8} {arm:<8} {below:>13} {sum(r['ratio'] for r in draws) / len(draws):>11.3f}")
        svg.text(xmap(k + 0.51), y + h - 28, label, size=12, fill=INK, anchor="middle")
    callout(svg, xmap(0.04), ymap(1), "pass: whole interval under this line (18 of 20 needed)", 26, -116)
    better_hint(svg, x, y, w, h, "right", label="detects the fade", reverse=True)
    height = footnote(svg, ["scripts/t1626.py at 56424d58", "ZL3b 3b, IT2a, GC2a paragraph lines"],
                      host_specs(), [], y + h + 34, "https://github.com/nmoinvaz/voynich-log")
    (OUT / "control.svg").write_text(svg.finish(height), encoding="utf-8")


if __name__ == "__main__":
    main()
