"""Draw results/t1756/t1756.svg from the committed score."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import data_graphs as g  # noqa: E402

OUT = ROOT / "results" / "t1756"
WIDTH, LEFT, TOP, PLOT, ROW = 880, 230, 100, 540, 46
LO, HI = -2.5, 1.5


def rows_of(data):
    """(name, word not held, word held) for each pooled reading."""
    side = data["not_deciding"]
    held = side["word_held"]
    return [("all 11 manuscripts", data["deciding"], held["all"]),
            ("without H1", side["without_H1"], side["word_held_without_H1"]),
            ("same word", side["same_word"], held["same_word"]),
            ("different words", side["different_words"], held["different_words"]),
            ("within a line", side["within_line"], held["within_line"]),
            ("across a line break", side["across_line"], held["across_line"])]


def main():
    data = json.loads((OUT / "score.json").read_text(encoding="utf-8"))
    rows = rows_of(data)
    height = ROW * len(rows)

    svg = g.Svg(WIDTH)
    g.caption(svg, 16, 24, "Does a scribe repeat the abbreviation choice just made?",
              "Agreement of consecutive twin tokens above 10,000 reorderings within page and place "
              "on the line, without and with the word held.")
    g.legend(svg, LEFT + PLOT, TOP - 24,
             (("page x place (decides)", g.SERIES[0]), ("page x place x word", g.SERIES[1])))
    x = g.Axis(LO, HI, LEFT, LEFT + PLOT)
    for v in g.nice_ticks(LO, HI, 8):
        svg.line(x(v), TOP, x(v), TOP + height, g.GRID)
        svg.text(x(v), TOP + height + 15, f"{v:g}", size=11, anchor="middle", tabular=True)
    svg.line(x(0), TOP, x(0), TOP + height, g.INK_SOFT)
    svg.line(LEFT, TOP + height, LEFT + PLOT, TOP + height, g.INK_SOFT)
    svg.text(LEFT + PLOT / 2, TOP + height + 34, "excess agreement (points of units)",
             size=12, fill=g.INK, anchor="middle")
    svg.text(LEFT + PLOT, TOP - 6, "| = 99th percentile of that null", size=11, fill=g.INK,
             anchor="end")

    print(f"{'reading':22} {'null':10} {'units':>6} {'excess':>8} {'null_q99':>9} {'p':>7}")
    for i, (name, *pair) in enumerate(rows):
        top = TOP + ROW * i
        if i:
            svg.line(16, top, LEFT + PLOT, top, g.GRID)
        svg.text(LEFT - 12, top + ROW / 2, name, size=11, fill=g.INK, anchor="end")
        svg.text(LEFT - 12, top + ROW / 2 + 13, f"{pair[0]['units']:,} units", size=10,
                 anchor="end", tabular=True)
        for k, v in enumerate(pair):
            null = ("word free", "word held")[k]
            print(f"{name:22} {null:10} {v['units']:6} {v['excess_points']:8.3f} "
                  f"{v['null_q99']:9.3f} {v['p']:7.4f}")
            cy = top + 14 + 18 * k
            tip = (f"{name}, {null}: {v['excess_points']:+.2f} points, "
                   f"null q99 {v['null_q99']:+.2f}, p {v['p']:.4f}")
            q99 = x(v["null_q99"])
            svg.line(q99, cy - 7, q99, cy + 7, g.SERIES[k], 2)
            g.marker(svg, "circle", x(min(v["excess_points"], HI)), cy, g.SERIES[k], tip)
            if v["excess_points"] > HI:
                svg.text(x(HI) + 10, cy + 4, f"{v['excess_points']:+.1f}, off scale",
                         size=11, fill=g.INK, tabular=True)

    for k, v, label, dx in ((0, data["deciding"], "decides", -90),
                            (1, data["not_deciding"]["word_held"]["all"], "word held", 80)):
        g.callout(svg, x(v["excess_points"]), TOP + 14 + 18 * k,
                  f"{label}: {v['excess_points']:+.2f}, p {v['p']:.4f}", dx=dx, dy=0)
    g.better_hint(svg, LEFT, TOP, PLOT, height, "axis", label="alike")
    total = g.footnote(svg, ["scripts/t1756_repeat.py 6b274bc0", "Herne and Berlin manuscripts"],
                       g.host_specs(), ["Most Herne pages are machine readings"],
                       TOP + height + 34, repo_url="https://github.com/nmoinvaz/voynich-log")
    (OUT / "t1756.svg").write_text(svg.finish(total), encoding="utf-8")


if __name__ == "__main__":
    main()
