"""Graph of T1732's mean product on consensus and on all tokens, against the consensus null."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_graphs import (GRID, INK, INK_SOFT, SERIES, Svg, axes, better_hint, callout, caption,  # noqa: E402
                         footnote, host_specs, legend, marker)

OUT = Path(__file__).resolve().parents[1] / "results" / "t1732"
ROWS = (("all", "all twins"), ("class e", "e runs"), ("class i", "i runs"))


def main():
    score = json.loads((OUT / "score_IT2a.json").read_text(encoding="utf-8"))
    consensus, every = score["consensus"], score["not_deciding"]["all_tokens"]
    svg = Svg(720)
    x, y, w, h = 96, 76, 520, 200
    caption(svg, 16, 32, f"T1732: the shared stroke lean holds on agreed words ({score['verdict']})",
            "Mean product of twin z scores on a page. Bar: consensus null, median to 99th percentile. "
            "Tick: its largest of 10,000 draws.")
    xmap, ymap = axes(svg, x, y, w, h, (-0.2, 3.0), (-0.5, 2.5),
                      "mean product of twin z scores", "twins pooled",
                      xfmt=lambda v: f"{v:g}", yfmt=lambda v: ROWS[2 - round(v)][1])
    print("group    pairs kept  consensus       p  pairs all  all tokens       p  null q99  null max")
    for k, (group, name) in enumerate(ROWS):
        ours, theirs = consensus["groups"][group], every["groups"][group]
        py = ymap(2 - k)
        x0, x1 = xmap(ours["null_median"]), xmap(ours["null_q99"])
        svg.add(f'<rect x="{x0:.1f}" y="{py - 7:.1f}" width="{x1 - x0:.1f}" height="14" fill="{INK_SOFT}" '
                f'fill-opacity="0.35"><title>{name}: null median {ours["null_median"]:.3f}, '
                f'99th percentile {ours["null_q99"]:.3f}</title></rect>')
        svg.line(xmap(ours["null_max"]), py - 9, xmap(ours["null_max"]), py + 9, INK_SOFT, 2)
        marker(svg, "diamond", xmap(theirs["observed"]), py + 8, SERIES[-1],
               f"{name}, all tokens: {theirs['observed']:.3f}")
        marker(svg, "circle", xmap(ours["observed"]), py - 8, SERIES[0],
               f"{name}, consensus: {ours['observed']:.3f}")
        print(f"{name:<9}{consensus['products'][group]:>10}  {ours['observed']:>9.4f}  {ours['p']:.4f}  "
              f"{every['products'][group]:>9}  {theirs['observed']:>10.4f}  {theirs['p']:.4f}  "
              f"{ours['null_q99']:>8.4f}  {ours['null_max']:>8.4f}")
    main_row = consensus["groups"]["all"]
    callout(svg, xmap(main_row["observed"]), ymap(2) - 8,
            f"{main_row['observed']:.2f}, p = {main_row['p']:.4f}", dx=60, dy=-6)
    better_hint(svg, x, y, w, h, "axis", label="more shared")
    legend(svg, 704, 66, [("consensus tokens (5,506)", SERIES[0]), ("all tokens (5,987)", SERIES[-1])])
    height = footnote(svg, ["scripts/t1732.py, plan e1f6d1df", "IT2a-n, ZL3b-n and GC2a-n IVTFF"],
                      host_specs(), [],
                      y + h + 40, "https://github.com/nmoinvaz/voynich-log")
    (OUT / "shared_lean.svg").write_text(svg.finish(height), encoding="utf-8")


if __name__ == "__main__":
    main()
