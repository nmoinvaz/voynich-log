"""Draw results/t1758/t1758.svg from the committed score and side readings."""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import data_graphs as g  # noqa: E402

OUT = ROOT / "results" / "t1758"
WIDTH, LEFT, TOP, PLOT, ROW = 960, 250, 92, 590, 24
LO, HI, PLANTED = -1.4, 1.4, 0.3


def load(name):
    return json.loads((OUT / name).read_text(encoding="utf-8"))


def main():
    deciding, side = load("score.json")["deciding"], load("sides.json")
    pooled = [("all 11 manuscripts (decides)", deciding),
              ("without H1", side["without_H1"]),
              ("mid-line words only", side["mid_line_only"]),
              ("line-first words only", side["line_first_only"]),
              ("j and v read as i and u", side["initial_j_and_v_read_as_i_and_u"])]
    each = sorted(side["per_manuscript"].items(), key=lambda kv: -kv[1]["log_odds_ratio"])
    rows = pooled + [None] + each
    height = ROW * len(rows)

    svg = g.Svg(WIDTH)
    g.caption(svg, 16, 24, "No vowel or consonant effect of the next word on how scribes abbreviate",
              "Log odds ratio of the abbreviated form before a vowel against before a consonant, "
              "page, word and line place held.")
    g.legend(svg, LEFT + PLOT, TOP - 20, (("observed", g.SERIES[0]), ("95% of permutations", g.SERIES[-1])))
    x = g.Axis(LO, HI, LEFT, LEFT + PLOT)
    for v in (-1.2, -0.9, -0.6, -0.3, 0, 0.3, 0.6, 0.9, 1.2):
        svg.line(x(v), TOP + height, x(v), TOP + height + 4, g.INK_SOFT)
        svg.text(x(v), TOP + height + 17, f"{v:+g}" if v else "0", size=11, anchor="middle", tabular=True)

    print(f"{'reading':32} {'cells':>6} {'log_odds':>9} {'null_q95':>9} {'p':>7}")
    for i, row in enumerate(rows):
        cy = TOP + ROW * i + ROW / 2
        if row is None:
            svg.line(16, cy, LEFT + PLOT, cy, g.INK_SOFT)
            svg.text(LEFT + PLOT, cy - 5, "each manuscript alone, below", size=11, anchor="end")
            continue
        name, v = row
        band = v["null_abs_q95"]
        print(f"{name:32} {v['informative_cells']:6} {v['log_odds_ratio']:9.3f} {band:9.3f} {v['p']:7.4f}")
        left, right = x(max(LO, -band)), x(min(HI, band))
        svg.add(f'<rect x="{left:.1f}" y="{cy - 7:.1f}" width="{right - left:.1f}" height="14" '
                f'fill="{g.SERIES[-1]}" fill-opacity="0.35"/>')
        svg.text(LEFT - 10, cy + 4, f"{name}, {v['informative_cells']:,} cells", size=11, fill=g.INK,
                 anchor="end", tabular=True)
        limit = "unbounded" if math.isinf(band) else f"{band:.3f}"
        g.marker(svg, "circle", x(v["log_odds_ratio"]), cy, g.SERIES[0],
                 f"{name}: {v['log_odds_ratio']:+.3f}, null 95% {limit}, p {v['p']:.4f}")
    svg.line(x(0), TOP, x(0), TOP + height, g.INK_SOFT)
    for v in (-PLANTED, PLANTED):
        svg.add(f'<line x1="{x(v):.1f}" y1="{TOP}" x2="{x(v):.1f}" y2="{TOP + height}" '
                f'stroke="{g.SERIES[1]}" stroke-width="1.5" stroke-dasharray="4 3"/>')
    g.callout(svg, x(PLANTED), TOP + ROW / 2, "planted +0.3: found in 998 of 1,000", dx=30, dy=-1)
    svg.line(LEFT, TOP + height, LEFT + PLOT, TOP + height, g.INK_SOFT)
    svg.text(LEFT + PLOT / 2, TOP + height + 36, "log odds ratio (0 = the next word is ignored)",
             size=12, fill=g.INK, anchor="middle")
    g.better_hint(svg, LEFT, TOP, PLOT, height, "axis", label="before vowel")
    total = g.footnote(svg, ["scripts/t1758.py e7cdf902", "Herne and Berlin manuscripts"],
                       g.host_specs(),
                       [f"{deciding['informative_units']:,} of {deciding['units']:,} units sit in a cell "
                        "with both forms and both classes"],
                       TOP + height + 36, repo_url="https://github.com/nmoinvaz/voynich-log")
    (OUT / "t1758.svg").write_text(svg.finish(total), encoding="utf-8")


if __name__ == "__main__":
    main()
