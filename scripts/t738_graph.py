"""Draw the word-length D beside drawing gaps with each line trait, from results/t738/observed.json."""
import json
from pathlib import Path

import data_graphs as G

OUT = Path(__file__).resolve().parents[1] / "results/t738"
CELLS = ("ZL3b-A", "ZL3b-B", "IT2a-A", "IT2a-B")
SERIES = (("segment", "rest of the segment"), ("interior", "rest of the segment, line-edge words out"))


def main():
    saved = json.loads((OUT / "observed.json").read_text())
    W, L, gap, Ri, Top, step = 900, 72, 40, 24, 132, 46
    width = (W - L - Ri - gap) / 2
    h = step * len(CELLS)
    lo, hi = -.8, .8

    svg = G.Svg(W)
    svg.text(16, 26, "Word lengths beside drawing gaps: no verdict, the gate is too weak", size=16, weight="bold")
    svg.text(16, 47, "Target word minus the other words, in word SDs, with 95% page intervals. "
                     "All 24 gate cells found the planted half trait under 16 of 20 times.")
    G.legend(svg, W - Ri, 70, [(label, G.SERIES[i]) for i, (_, label) in enumerate(SERIES)])
    G.marker(svg, "diamond", L + 6, 66, G.INK_SOFT, "The line trait")
    svg.text(L + 18, 70, "the trait at line edges", size=11)
    for p, (target, title) in enumerate((("First", "First word after a drawing"),
                                         ("Last", "Last word before a drawing"))):
        x0 = L + p * (width + gap)

        def X(v):
            return x0 + (v - lo) / (hi - lo) * width

        svg.text(x0, Top - 14, title, size=13, weight="bold")
        for v in (-.8, -.6, -.4, -.2, 0, .2, .4, .6, .8):
            svg.line(X(v), Top, X(v), Top + h, G.GRID)
            svg.text(X(v), Top + h + 15, f"{v:g}", size=11, anchor="middle", tabular=True)
        svg.line(X(0), Top, X(0), Top + h, G.INK_SOFT, 1)
        svg.text(x0 + width / 2, Top + h + 32, "D (0 = no different)", size=12, anchor="middle")
        for i, cell in enumerate(CELLS):
            y = Top + step * i + step / 2
            if not p:
                svg.text(L - 12, y + 4, cell, anchor="end", size=12)
            trait = saved["traits"][cell][target]
            G.marker(svg, "diamond", X(trait), y - 14, G.INK_SOFT, f"{cell} line trait: {trait:+.3f}")
            print(target, cell, f"trait {trait:+.3f}")
            for j, (scope, label) in enumerate(SERIES):
                r = saved["observed"][f"{cell} {target} {scope}"]
                at = y + 14 * j
                svg.line(X(r["lo"]), at, X(r["hi"]), at, G.SERIES[j], 2)
                G.marker(svg, "circle", X(r["point"]), at, G.SERIES[j],
                         f"{cell}, {label}: {r['point']:+.3f} ({r['lo']:+.3f} to {r['hi']:+.3f}), "
                         f"{r['targets']} words")
                print(target, cell, scope, f"{r['point']:+.4f} {r['lo']:+.4f} {r['hi']:+.4f}")
    height = G.footnote(svg, ["ZL3b-n, IT2a-n", "t738_gaps.py"], G.host_specs(), [],
                        Top + h + 46, repo_url="https://github.com/nmoinvaz/voynich-log")
    (OUT / "t738.svg").write_text(svg.finish(height))


if __name__ == "__main__":
    main()
