"""Graph of the T1652 score: the IT2a q-next gap by each word's fifth of the line."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_graphs import (INK, INK_SOFT, SERIES, Svg, axes, better_hint, callout, caption,  # noqa: E402
                         footnote, host_specs, legend, marker)

OUT = Path(__file__).resolve().parents[1] / "results" / "t1652"


def main():
    d = json.loads((OUT / "score.json").read_text())["IT2a"]
    every = d["all"]
    flat, strat, base = (100 * every[k] for k in ("unstratified", "stratified", "null_mean"))
    svg = Svg(780)
    caption(svg, 16, 22, "T1652: the sh-then-q gap holds at every place on the line (IT2a)",
            "Share of next words starting with q after sh twins minus after ch twins, by fifth of the line.")
    legend(svg, 700, 62, [("by the sh/ch word's fifth", SERIES[0]), ("by the next word's fifth", SERIES[1])])
    x, y, w, h = 76, 76, 624, 320
    xmap, ymap = axes(svg, x, y, w, h, (0.5, 5.5), (0, 20), "fifth of the line (1 = leftmost)",
                      "q-next gap, sh minus ch (percentage points)",
                      xfmt=lambda v: f"{v:g}" if v == int(v) else "", yfmt=lambda v: f"{v:g}")
    lines = [(strat, INK, "", f"all tokens, place held fixed {strat:+.1f}"),
             (flat / 4, INK_SOFT, "6 4", f"refuted below {flat / 4:+.1f} (a quarter of unstratified {flat:+.1f})"),
             (base, INK_SOFT, "2 3", f"from twin types alone, labels permuted {base:+.1f}")]
    for value, color, dash, label in lines:
        py = ymap(value)
        svg.add(f'<line x1="{x}" y1="{py:.1f}" x2="{x + w}" y2="{py:.1f}" stroke="{color}" stroke-width="1.5" '
                f'stroke-dasharray="{dash}"/>')
        left, drop = {"": (xmap(1.3), 16), "6 4": (x + 6, 15), "2 3": (x + 6, -7)}[dash]
        svg.text(left, py + drop, label, size=11, fill=INK)
    print(f"all: unstratified {flat:+.2f}  stratified {strat:+.2f}  twin types {base:+.2f}")
    print("fifth  word_gap  next_gap")
    for b in range(5):
        values = []
        for key, shift, shape, color, who in (("by_bin", -0.08, "circle", SERIES[0], "sh/ch word"),
                                              ("by_next_bin", 0.08, "square", SERIES[1], "next word")):
            g = d[key][b]
            values.append(100 * g["stratified"])
            marker(svg, shape, xmap(b + 1 + shift), ymap(values[-1]), color,
                   f"{who} in fifth {b + 1}: {values[-1]:+.2f} points, {g['sh']} sh and {g['ch']} ch tokens")
        print(f"{b + 1:<6} {values[0]:+.2f}    {values[1]:+.2f}")
    low = 100 * d["by_next_bin"][0]["stratified"]
    callout(svg, xmap(1.08), ymap(low), "lowest: next word in the first fifth", dx=34, dy=16)
    better_hint(svg, x, y, w, h, "right", label="stronger link")
    height = footnote(svg, ["t1652_score.py at 8c3d267f", "IT2a-n"], host_specs(), [], y + h + 34,
                      "https://github.com/nmoinvaz/voynich-log")
    (OUT / "score.svg").write_text(svg.finish(height), encoding="utf-8")


if __name__ == "__main__":
    main()
