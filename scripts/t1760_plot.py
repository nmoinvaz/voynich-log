"""Draw results/t1760/t1760.svg from the committed score and side readings."""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import data_graphs as g  # noqa: E402

OUT = ROOT / "results" / "t1760"
WIDTH, LEFT, TOP, PLOT, ROW = 960, 280, 108, 560, 24
LO, HI, PLANTED = -0.9, 0.9, 0.3


def load(name):
    return json.loads((OUT / name).read_text(encoding="utf-8"))


def main():
    deciding, side = load("score.json")["deciding"], load("sides.json")
    pooled = [("mark as consonant (decides)", deciding),
              ("mark-ending words left out", side["without_mark_ending_words"]),
              ("previous word as expanded", side["previous_word_as_expanded"]),
              ("final ij read as a vowel", side["final_ij_read_as_a_vowel"]),
              ("without H1", side["without_H1"]),
              ("mid-line words only", side["mid_line_only"]),
              ("line-final words only", side["line_final_only"])]
    each = sorted(side["per_manuscript"].items(), key=lambda kv: -kv[1]["log_odds_ratio"])
    rows = pooled + [None] + each
    height = ROW * len(rows)

    svg = g.Svg(WIDTH)
    g.caption(svg, 16, 24, "A slight lean to the short form after a vowel, short of the fixed bar",
              "Log odds ratio of the abbreviated form after a vowel against after a consonant, "
              "page, word and line place held.")
    z = side["three_classes"]["z_by_letter"]
    svg.text(16, 56, f"Not deciding, z of the abbreviated count by previous word: ends in a vowel "
             f"{z['vowel']:+.2f}, in a mark {z['mark']:+.2f}, in another consonant {z['consonant']:+.2f}.", size=10)
    g.legend(svg, LEFT + PLOT - 150, TOP - 20,
             (("observed", g.SERIES[0]), ("95% of permutations", g.SERIES[-1])))
    x = g.Axis(LO, HI, LEFT, LEFT + PLOT)
    for v in (-0.9, -0.6, -0.3, 0, 0.3, 0.6, 0.9):
        svg.line(x(v), TOP + height, x(v), TOP + height + 4, g.INK_SOFT)
        svg.text(x(v), TOP + height + 17, f"{v:+g}" if v else "0", size=11, anchor="middle", tabular=True)
    svg.text(WIDTH - 24, TOP - 6, "p", size=11, fill=g.INK, anchor="end")

    print(f"{'reading':32} {'cells':>6} {'log_odds':>9} {'null_q95':>9} {'p':>7}")
    for i, row in enumerate(rows):
        cy = TOP + ROW * i + ROW / 2
        if row is None:
            svg.line(16, cy, LEFT + PLOT, cy, g.INK_SOFT)
            svg.text(LEFT + PLOT, cy - 5, "each manuscript alone, below", size=11, anchor="end")
            continue
        name, v = row
        band, value = v["null_abs_q95"], v["log_odds_ratio"]
        print(f"{name:32} {v['informative_cells']:6} {value:9.3f} {band:9.3f} {v['p']:7.4f}")
        left, right = x(max(LO, -band)), x(min(HI, band))
        svg.add(f'<rect x="{left:.1f}" y="{cy - 7:.1f}" width="{right - left:.1f}" height="14" '
                f'fill="{g.SERIES[-1]}" fill-opacity="0.35"/>')
        svg.text(LEFT - 10, cy + 4, f"{name}, {v['informative_cells']:,} cells", size=11, fill=g.INK,
                 anchor="end", tabular=True)
        svg.text(WIDTH - 24, cy + 4, f"{v['p']:.4f}", size=11, fill=g.INK, anchor="end", tabular=True)
        if math.isinf(value):
            svg.text(x(LO) + 4, cy + 4, "← no finite value", size=11, fill=g.INK)
            continue
        limit = "unbounded" if math.isinf(band) else f"{band:.3f}"
        g.marker(svg, "circle", x(value), cy, g.SERIES[0],
                 f"{name}: {value:+.3f}, null 95% {limit}, p {v['p']:.4f}")
    svg.line(x(0), TOP, x(0), TOP + height, g.INK_SOFT)
    for v in (-PLANTED, PLANTED):
        svg.add(f'<line x1="{x(v):.1f}" y1="{TOP}" x2="{x(v):.1f}" y2="{TOP + height}" '
                f'stroke="{g.SERIES[1]}" stroke-width="1.5" stroke-dasharray="4 3"/>')
    g.callout(svg, x(PLANTED), TOP + ROW / 2, "planted +0.3: found in 1,000 of 1,000", dx=26, dy=-1)
    svg.line(LEFT, TOP + height, LEFT + PLOT, TOP + height, g.INK_SOFT)
    svg.text(LEFT + PLOT / 2, TOP + height + 36, "log odds ratio (0 = the previous word is ignored)",
             size=12, fill=g.INK, anchor="middle")
    g.better_arrow(svg, LEFT + PLOT - 90, TOP + height + 34, LEFT + PLOT, TOP + height + 34,
                   label="commoner after a vowel")
    total = g.footnote(svg, ["scripts/t1760.py 9d01c409", "Herne and Berlin manuscripts"],
                       g.host_specs(),
                       [],
                       TOP + height + 36, repo_url="https://github.com/nmoinvaz/voynich-log")
    (OUT / "t1760.svg").write_text(svg.finish(total), encoding="utf-8")


if __name__ == "__main__":
    main()
