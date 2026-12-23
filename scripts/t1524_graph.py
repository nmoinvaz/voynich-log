"""T1524: the five kept intervals against the 50% and 80% bars. Usage: t1524_graph.py RESULTS_DIR"""
import csv
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import data_graphs as g  # noqa: E402

LEFT, TOP, W, H = 110, 66, 620, 330


def main(out):
    rows = list(csv.DictReader(open(out / "intervals.csv", encoding="utf-8")))
    ends = [100 * float(r[k]) for r in rows for k in ("lo", "hi", "naive_lo", "naive_hi")]
    lo, hi = 50 * math.floor(min(ends) / 50), 50 * math.ceil(max(ends) / 50)
    names = {len(rows) - i: r["language"] for i, r in enumerate(rows)}
    svg = g.Svg(840)
    g.caption(svg, 16, 22, "Coupling kept across verse lines, 95% intervals",
              "200 bootstraps over blocks of 100 verses. The rule reads the blue interval only.")
    x, y = g.axes(svg, LEFT, TOP, W, H, (lo, hi), (0.5, len(rows) + 0.5),
                  "coupling kept across verse lines (% of within-line)", "language",
                  xfmt=lambda v: f"{v:.0f}%", yfmt=lambda v: names.get(round(v), ""))
    for bar in (50, 80):
        svg.line(x(bar), TOP, x(bar), TOP + H, g.INK, 1)
        svg.text(x(bar), TOP - 6, f"{bar}% bar", size=10, fill=g.INK, anchor="end" if bar == 50 else "start")
    for i, r in enumerate(rows):
        row = len(rows) - i
        for k, (a, m, b, color, what) in enumerate((
                (r["lo"], r["kept"], r["hi"], g.SERIES[0], "copies together"),
                (r["naive_lo"], r["naive_median"], r["naive_hi"], g.SERIES[-1], "plain bootstrap, median"))):
            a, m, b = (100 * float(v) for v in (a, m, b))
            py = y(row) - 7 + 15 * k
            svg.line(x(a), py, x(b), py, color, 3)
            for end in (a, b):
                svg.line(x(end), py - 4, x(end), py + 4, color, 2)
            g.marker(svg, "circle", x(m), py, color, f"{r['language']}, {what}: {m:.1f}% [{a:.1f}, {b:.1f}]")
        svg.text(LEFT + W + 8, y(row) - 3, f"{100 * float(r['kept']):.0f}%", size=11, fill=g.INK, tabular=True)
    g.legend(svg, LEFT + W, 40, [("copies together (decides)", g.SERIES[0]),
                                  ("plain bootstrap (beside)", g.SERIES[-1])])
    g.better_hint(svg, LEFT, TOP, W, H, where="axis", label="resets more", reverse=True)
    height = g.footnote(svg, ["scripts/t1524_kept.py, T119's verses"], g.host_specs(), [],
                        TOP + H + 40, repo_url="github.com/nmoinvaz/voynich-log")
    (out / "kept.svg").write_text(svg.finish(height), encoding="utf-8")
    print("| language | kept | 95% interval | plain interval |\n|---|---:|---|---|")
    for r in rows:
        print(f"| {r['language']} | {float(r['kept']):.1%} | {float(r['lo']):.1%} to {float(r['hi']):.1%} "
              f"| {float(r['naive_lo']):.1%} to {float(r['naive_hi']):.1%} |")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
