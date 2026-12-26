"""Each clean plant: the search's score against the true-pairs table, and the share of entries in their own
paragraph. Usage: python3.14 -B -s scripts/t1813_graph.py"""
import csv
import math
from pathlib import Path

import t1805_data_graphs as G

OUT = Path(__file__).resolve().parent.parent / "results/t1813"
BOOKS = {"antidotarium": ("Antidotarium Nicolai", 138), "circa": ("Circa instans", 205)}


def main():
    with open(OUT / "compare.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    gaps = [float(r["score"]) - float(r["true_table_score"]) for r in rows]
    lo, hi = 10 * math.floor(min(gaps) / 10), 10 * math.ceil(max(gaps) / 10)
    svg = G.Svg(760)
    svg.text(16, 24, "Clean planted copies under the harder search, 20 seeds per book", size=15, fill=G.INK,
             weight="bold")
    svg.text(16, 44, "circle: found at p <= .01; square: not found", size=11)
    G.legend(svg, 744, 44, [(t, G.SERIES[i]) for i, (t, _) in enumerate(BOOKS.values())])
    x, y, w, h = 66, 62, 640, 320
    xm, ym = G.axes(svg, x, y, w, h, (lo, hi), (0, 100), "search score minus the true-pairs table's score",
                    "entries in their own paragraph (%)", xfmt=lambda v: f"{v:g}")
    svg.line(xm(0), y, xm(0), y + h, G.INK_SOFT)
    svg.text(xm(0) - 4, y + 14, "true-pairs table", size=10, anchor="end")
    print("book", "seed", "gap", "share_right", "found", sep="\t")
    for r, gap in zip(rows, gaps):
        i = list(BOOKS).index(r["book"])
        title, n = BOOKS[r["book"]]
        share, found = 100 * int(r["entries_right"]) / n, int(r["found_01"])
        G.marker(svg, "circle" if found else "square", xm(gap), ym(share), G.SERIES[i],
                 f"{title}, seed {r['seed']}: {gap:+.1f}, {share:.0f}%, {'found' if found else 'not found'}")
        print(r["book"], r["seed"], f"{gap:+.2f}", f"{share:.1f}", found, sep="\t")
    worst = min(range(len(rows)), key=lambda k: int(rows[k]["entries_right"]) / BOOKS[rows[k]["book"]][1])
    G.callout(svg, xm(gaps[worst]), ym(100 * int(rows[worst]["entries_right"]) / 138),
              "Antidotarium: found 5 of 20; Circa instans: 20 of 20", dx=60, dy=-14)
    G.better_hint(svg, x, y, w, h, "right")
    height = G.footnote(svg, ["scripts/t1813_search.py on planted sections; no manuscript heads or order read"],
                        "", [], 434, "https://github.com/nmoinvaz/voynich-log")
    (OUT / "clean.svg").write_text(svg.finish(height))


if __name__ == "__main__":
    main()
