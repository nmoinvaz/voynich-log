"""Draw aiin's B line-opening ratio before and after holding the first glyph, from results/t733."""
import json
from pathlib import Path

import data_graphs as G

OUT = Path(__file__).resolve().parents[1] / "results/t733"
READINGS = ("ZL3b", "IT2a", "GC2a")
SERIES = ("any word of the line", "a word of the line with the same first glyph")


def main():
    saved = json.loads((OUT / "observed.json").read_text())["forward"]
    like = json.loads((OUT / "after.json").read_text())
    panels = [
        ("Opens over expected", "The registered ratio",
         {n: (saved[f"{n}-B aiin"]["kept_whole"], [saved[f"{n}-B aiin"][x] for x in ("point", "lo", "hi")])
          for n in READINGS}),
        ("Line-matched", "Opener left out of the comparison; after the result",
         {n: (like[f"{n}-B"], saved[f"{n}-B aiin"]["matched"]) for n in READINGS}),
    ]
    W, L, gap, Ri, Top, step = 900, 62, 40, 24, 128, 44
    width = (W - L - Ri - gap) / 2
    h = step * len(READINGS)
    lo, hi = .8, 2.4

    svg = G.Svg(W)
    svg.text(16, 26, "Holding the first glyph removes half or more of aiin's line-opening excess", size=16, weight="bold")
    svg.text(16, 47, "How often aiin opens a continuing line, against the comparison word. Same lines in both series, "
                     "95% page intervals.")
    G.legend(svg, W - Ri, 68, [(name, G.SERIES[i]) for i, name in enumerate(SERIES)])
    for p, (title, sub, values) in enumerate(panels):
        x0 = L + p * (width + gap)

        def X(v):
            return x0 + (v - lo) / (hi - lo) * width

        svg.text(x0, Top - 30, title, size=13, weight="bold")
        svg.text(x0, Top - 13, sub, size=11)
        for v in (.8, 1, 1.2, 1.4, 1.6, 1.8, 2, 2.2, 2.4):
            svg.line(X(v), Top, X(v), Top + h, G.GRID)
            svg.text(X(v), Top + h + 15, f"{v:g}", size=11, anchor="middle", tabular=True)
        svg.line(X(1), Top, X(1), Top + h, G.INK_SOFT, 1)
        svg.text(x0 + width / 2, Top + h + 32, "ratio (1 = no preference)", size=12, anchor="middle")
        for i, name in enumerate(READINGS):
            y = Top + step * i + step / 2
            if not p:
                svg.text(L - 12, y + 4, name, anchor="end", size=12)
            for j, (point, low, high) in enumerate(values[name]):
                at = y + 14 * j - 7
                svg.line(X(low), at, X(high), at, G.SERIES[j], 2)
                G.marker(svg, "circle", X(point), at, G.SERIES[j],
                         f"{name}, {SERIES[j]}: {point:.2f} ({low:.2f} to {high:.2f})")
                print(title, name, SERIES[j], f"{point:.3f} {low:.3f} {high:.3f}")
    height = G.footnote(svg, ["ZL3b-n, IT2a-n, GC2a-n", "t733_strata.py, t733_after.py"], G.host_specs(), [],
                        Top + h + 46, repo_url="https://github.com/nmoinvaz/voynich-log")
    (OUT / "t733.svg").write_text(svg.finish(height))


if __name__ == "__main__":
    main()
