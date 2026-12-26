"""Each clean plant: T1813's and T1819's best score against the true-pairs table's, and whether the plant is found.
Usage: python3.14 -B -s scripts/t1819_graph.py (after scripts/t1819_compare.py)"""
import csv
import math
from pathlib import Path

import data_graphs as G

OUT = Path(__file__).resolve().parent.parent / "results/t1819"
BOOKS = {"antidotarium": "Antidotarium Nicolai", "circa": "Circa instans"}


def main():
    with open(OUT / "compare.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    searches = (("T1819 search", "score", "found_01", G.SERIES[0], .18),
                ("T1813 search", "t1813_score", "t1813_found_01", G.SERIES[-1], -.18))
    gap = lambda r, column: float(r[column]) - float(r["true_table_score"])
    gaps = [gap(r, s[1]) for r in rows for s in searches]
    lo, hi = 10 * math.floor(min(gaps) / 10), 10 * math.ceil(max(gaps) / 10)

    svg = G.Svg(760)
    svg.text(16, 24, "Clean planted copies: each search's best score against the true-pairs table's", size=15,
             fill=G.INK, weight="bold")
    svg.text(16, 44, "circle: found at p <= .01; square: not found", size=11)
    G.legend(svg, 744, 44, [(s[0], s[3]) for s in searches])
    x, w, h = 66, 640, 220
    print("book", "seed", "t1813_gap", "t1813_found", "t1819_gap", "t1819_found", sep="\t")
    for panel, (book, title) in enumerate(BOOKS.items()):
        mine = [r for r in rows if r["book"] == book]
        top = 62 + panel * (h + 96)
        found = [sum(int(r[s[2]]) for r in mine) for s in searches]
        y = G.caption(svg, x, top + 8, title,
                      f"found: T1819 {found[0]} of {len(mine)}, T1813 {found[1]} of {len(mine)}") - 14
        xm, ym = G.axes(svg, x, y, w, h, (99.4, 119.6), (lo, hi), "planted copy (seed)",
                        "score minus true table's (nats)", xfmt=lambda v: f"{v:g}", yfmt=lambda v: f"{v:g}")
        svg.line(x, ym(0), x + w, ym(0), G.INK_SOFT, 1.5)
        svg.text(x + w - 4, ym(0) + 13, "true-pairs table", size=10, anchor="end")
        for r in mine:
            seed = int(r["seed"])
            svg.line(xm(seed - .18), ym(gap(r, "t1813_score")), xm(seed + .18), ym(gap(r, "score")), G.GRID, 2)
            for name, column, hit, color, dx in searches:
                shape = "circle" if int(r[hit]) else "square"
                G.marker(svg, shape, xm(seed + dx), ym(gap(r, column)), color,
                         f"{name}, {title}, seed {seed}: {gap(r, column):+.1f}, "
                         f"{'found' if int(r[hit]) else 'not found'}")
            print(book, seed, f"{gap(r, 't1813_score'):+.2f}", r["t1813_found_01"], f"{gap(r, 'score'):+.2f}",
                  r["found_01"], sep="\t")
        missed = [r for r in mine if not int(r["found_01"])]
        if missed:
            r = next(r for r in missed if r["seed"] == "105")
            G.callout(svg, xm(105.18), ym(gap(r, "score")), "above the true table, still not found", dx=30, dy=-44)
        G.better_hint(svg, x, y, w, h, "right", label="higher")
    height = G.footnote(svg, ["T1819: scripts/t1819_search.py at ade0d7e8", "T1813: results/t1813 (F1895)",
                              "true-pairs table: results/t1805/diag_clean.csv"],
                        G.host_specs(), [], 62 + 2 * (h + 96) - 16, "https://github.com/nmoinvaz/voynich-log")
    (OUT / "clean.svg").write_text(svg.finish(height))


if __name__ == "__main__":
    main()
