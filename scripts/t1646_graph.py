"""Graph of T1646: each text's observed Q/k against its own shuffle null."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_graphs import (INK, INK_SOFT, SERIES, Svg, axes, better_hint, callout, caption,  # noqa: E402
                         footnote, host_specs, legend)

OUT = Path(__file__).resolve().parents[1] / "results" / "t1646"
NULL, FOUND, OTHER = SERIES[9], SERIES[0], SERIES[1]
XMAX, W, H, GAP = 9.0, 700, 104, 44


def main():
    score = json.loads((OUT / "score.json").read_text())
    reference, texts, whole = score["reference_Qk"], score["texts"], score["whole"]
    others = score["other_cuts"]["vulgate"]
    panels = (("Vulgate, verse a line, deciding cut", texts["vulgate"]),
              ("Vulgate, whole (not deciding)", whole["vulgate"]),
              ("CREMMA lines, Latin prose, deciding", texts["cremma"]),
              ("Pliny, poured (not deciding, no control)", texts["pliny"]))

    def densities(result):
        k, total = len(result["classes"]), sum(result["null_counts"])
        return [(q / k, (q + 1) / k, count * k / total) for q, count in enumerate(result["null_counts"])]

    top = max(d for _, result in panels for _, _, d in densities(result))
    top = (int(top * 2) + 1) / 2

    svg = Svg(880)
    caption(svg, 16, 22, "T1646: drift along the line, each text against its own shuffles (control-failed)",
            f"Q/k is the mean squared z per letter class. GC2a's is {reference:.2f}. Only the whole Vulgate "
            "stands clear of its null.")
    legend(svg, 846, 62, [("null shuffles", NULL), ("observed", FOUND), ("20 other Vulgate cuts", OTHER)])
    y = 86
    print(f"{'text':<42} {'Q/k':>6} {'p':>7}")
    for index, (title, result) in enumerate(panels):
        svg.text(84, y - 8, f"{title}: {result['twin_tokens']:,} twin tokens, p = {result['p']:.4f}", size=12,
                 fill=INK, weight="bold")
        xmap, ymap = axes(svg, 84, y, W, H, (0, XMAX), (0, top), "Q/k (mean squared z per class)",
                          "density per Q/k", xfmt=lambda v: f"{v:g}", yfmt=lambda v: f"{v:g}")
        for lo, hi, density in densities(result):
            if density and lo < XMAX:
                svg.add(f'<rect x="{xmap(lo):.1f}" y="{ymap(density):.1f}" width="{xmap(hi) - xmap(lo):.1f}" '
                        f'height="{ymap(0) - ymap(density):.1f}" fill="{NULL}"/>')
        if index == 0:
            for cut in others:
                svg.line(xmap(cut["Qk"]), ymap(0), xmap(cut["Qk"]), ymap(0) - 16, OTHER, 2)
        svg.line(xmap(result["Qk"]), y, xmap(result["Qk"]), y + H, FOUND, 3)
        svg.text(xmap(result["Qk"]) + 6, y + 14, f"{result['Qk']:.2f}", size=11, fill=INK, weight="bold")
        svg.line(xmap(reference), y, xmap(reference), y + H, INK_SOFT, 1)
        svg.text(xmap(reference) - 4, y + 14, f"GC2a {reference:.2f}", size=11, fill=INK_SOFT, anchor="end")
        if index == 1:
            callout(svg, xmap(result["Qk"]), y + H / 2, "above all 10,000 shuffles", dx=40, dy=-10)
        print(f"{title:<42} {result['Qk']:>6.2f} {result['p']:>7.4f}")
        y += H + GAP + 24
    bottom = y - GAP - 24
    better_hint(svg, 84, bottom - H, W, H, "axis", label="drift")
    height = footnote(svg, ["t1646.py at 0e6bc341", "T1637 texts and class lists"], host_specs(),
                      ["one cut per text decides; the Vulgate's is low among 20 others"], bottom + 34,
                      "https://github.com/nmoinvaz/voynich-log")
    (OUT / "q_null.svg").write_text(svg.finish(height), encoding="utf-8")


if __name__ == "__main__":
    main()
