"""Share of planted books found, by the share of entries kept. Usage: python3.14 -B -s scripts/t1805_graph.py"""
import csv
from pathlib import Path

import t1805_data_graphs as G

OUT = Path(__file__).resolve().parent.parent / "results/t1805"
TITLES = {"antidotarium": "Antidotarium Nicolai (138 recipes)", "circa": "Circa instans (205 chapters)"}
KEPT, NOISE = (.5, .75, 1.0), (.3, .6)


def rows(name):
    with open(OUT / name) as f:
        return {(r["book"], r["arm"]): int(r["found_01"]) for r in csv.DictReader(f)}


def main():
    found = {**rows("summary.csv"), **rows("control_summary.csv")}
    svg = G.Svg(900)
    svg.text(16, 24, "Planted books found at p <= .01, 20 seeds per point", size=15, fill=G.INK, weight="bold")
    G.legend(svg, 884, 24, [("unevenness .3", G.SERIES[0]), ("unevenness .6", G.SERIES[1]),
                            ("clean control", G.SERIES[2]), ("competitors and fillers", G.SERIES[-1])])
    for n, book in enumerate(TITLES):
        x, y, w, h = 66 + n * 430, 60, 340, 260
        svg.text(x, y - 10, TITLES[book], size=12, fill=G.INK)
        xm, ym = G.axes(svg, x, y, w, h, (.4, 1.2), (0, 20), "share of the book's entries kept",
                        "plants found (of 20)", xfmt=lambda v: f"{v:g}")
        svg.line(x, ym(16), x + w, ym(16), G.INK_SOFT)
        svg.text(x + 4, ym(16) - 5, "usable bar: 16", size=10)
        for i, s in enumerate(NOISE):
            for k in KEPT:
                v = found[book, f"k{k} s{s}"]
                G.marker(svg, "circle", xm(k) + (i * 2 - 1) * 6, ym(v), G.SERIES[i], f"kept {k}, noise {s}: {v}/20")
        v = found[book, "clean"]
        G.marker(svg, "diamond", xm(1.0) + 20, ym(v), G.SERIES[2], f"clean control: {v}/20")
        svg.text(xm(1.0) + 30, ym(v) + 4, f"{v} (needs 18)", size=10, fill=G.INK)
        for i, arm in enumerate(("fillers", "drift 0.67 0.5", "drift 0.9 0.5")):
            v = found[book, arm]
            G.marker(svg, "square", xm(1.12) + (i - 1) * 9, ym(v), G.SERIES[-1], f"{arm}: {v}/20")
    G.better_hint(svg, 496, 60, 340, 260, "right")
    height = G.footnote(svg, ["scripts/t1805_align.py on planted sections; no manuscript heads or order read"],
                        "", [], 360, "https://github.com/nmoinvaz/voynich-log")
    (OUT / "found.svg").write_text(svg.finish(height))
    for k, v in sorted(found.items()):
        print(*k, v, sep="\t")


if __name__ == "__main__":
    main()
