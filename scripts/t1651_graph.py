"""Each Latin text's ratio and null 99th percentile against the Voynich's. Usage: t1651_graph.py"""
import json, math
from pathlib import Path

import data_graphs as g

OUT = Path(__file__).resolve().parent.parent / "results/t1651"
NAMES = {"pliny": "Pliny 20-27, poured", "vulgate": "Vulgate, poured"}
ROW = 18


def main():
    score = json.loads((OUT / "score.json").read_text())
    rows = []
    for key, r in score["texts"].items():
        name = f"{NAMES.get(key, key)} ({r['pages']} p. of {r['units'] / r['pages']:.0f})"
        rows.append((r["ratio"], r["null_q99"], name, key in NAMES))
    rows.sort(reverse=True)
    voynich, median = score["voynich"], score["latin_median"]
    top = math.ceil(max(voynich, *(max(r[0], r[1]) for r in rows)) * 1.05 * 2) / 2

    svg = g.Svg(760)
    g.caption(svg, 16, 24, "Vowel after c or s: page-to-page variation in Latin against the Voynich",
              "Chi-square / df of pages by vowel, 1.0 is sampling alone. In brackets: pages and vowels per page. "
              "Tick: permutation 99th percentile.")
    pour, own, null = "poured into GC2a page sizes", "CREMMA manuscript, own pages", "null 99th percentile"
    g.legend(svg, 744, 66, [(pour, g.SERIES[0]), (own, g.SERIES[1]), (null, g.SERIES[-1])])
    x, y, w, h = 260, 92, 400, ROW * len(rows)
    xmap, _ = g.axes(svg, x, y, w, h, (0, top), (0, len(rows)), "chi-square / df", "Latin text",
                     xfmt=lambda v: f"{v:.1f}", yfmt=lambda v: "\u00a0" * 36)
    for i, (ratio, q99, name, poured) in enumerate(rows):
        cy = y + ROW * (i + .5)
        svg.text(x - 8, cy + 4, name, size=11, anchor="end")
        svg.line(xmap(q99), cy - 6, xmap(q99), cy + 6, g.SERIES[-1], 2)
        g.marker(svg, "circle", xmap(ratio), cy, g.SERIES[0 if poured else 1],
                 f"{name}: {ratio:.3f}, null 99th {q99:.3f}")
    for value, label, color, width in ((voynich, f"Voynich {voynich:.3f}", g.SERIES[2], 3),
                                       (median, f"Latin median {median:.3f}", g.INK_SOFT, 1)):
        svg.line(xmap(value), y, xmap(value), y + h, color, width)
        svg.text(xmap(value), y - 6, label, size=11, fill=g.INK, anchor="start" if value == voynich else "end",
                 weight="bold")
    g.better_hint(svg, x, y, w, h, "axis", label="varies more")
    bottom = g.footnote(svg, ["scripts/t1651_run.py, seed 1651", "Voynich: T1632, GC2a"], g.host_specs(), ["page sizes differ, and the ratio grows with them"],
                        y + h + 48, "https://github.com/nmoinvaz/voynich-log")
    (OUT / "t1651.svg").write_text(svg.finish(bottom))
    print("| Text | ratio | null 99th |\n|---|---:|---:|")
    for ratio, q99, name, _ in rows:
        print(f"| {name} | {ratio:.3f} | {q99:.3f} |")
    print(f"| Voynich (T1632) | {voynich:.3f} | |\n| Latin median | {median:.3f} | |")


if __name__ == "__main__":
    main()
