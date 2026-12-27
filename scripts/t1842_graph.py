"""T1842: each control's accuracy by letter model, one panel per key, against the .80 bar.

Usage (from the repo root): python3.14 -B -s scripts/t1842_graph.py
Reads results/t1842/controls.csv and writes results/t1842/t1842.svg."""
import csv
from pathlib import Path

import data_graphs as G

OUT = Path(__file__).resolve().parent.parent / "results/t1842"
MODELS = ("latin", "herbal", "italian", "german", "czech", "french", "spanish", "greek", "hebrew", "coptic")
BAR = .80
STYLE = {0: ("clean", "circle", G.SERIES[0]), 1: ("noisy", "square", G.SERIES[1])}
# Offsets from the column centre, in columns: part A left, part B right, clean before noisy
OFFSET = {("A", 0): -.28, ("A", 1): -.14, ("B", 0): .14, ("B", 1): .28}
X, W, H = 66, 830, 300


def panel(svg, top, key, rows):
    svg.text(X, top - 10, f"Key {key}", size=12, fill=G.INK, weight="bold")
    xmap, ymap = G.axes(svg, X, top, W, H, (0, len(MODELS)), (0, 1), "letter model", "share of letters read",
                        xfmt=lambda v: "", yfmt=lambda v: f"{v:.1f}")
    for i, model in enumerate(MODELS):
        if i % 2:
            svg.line(xmap(i), top, xmap(i), top + H, G.GRID)
        svg.text(xmap(i + .5), top + H + 15, model, size=11, anchor="middle")
        for part, at in (("A", .29), ("B", .71)):
            svg.text(xmap(i + at), top + H - 7, part, size=10, anchor="middle")
    svg.add(f'<line x1="{X}" y1="{ymap(BAR):.1f}" x2="{X + W}" y2="{ymap(BAR):.1f}" stroke="{G.INK}" '
            f'stroke-width="1" stroke-dasharray="5 4"/>')
    svg.text(X + W - 4, ymap(BAR) + 13, ".80 bar", size=10, fill=G.INK, anchor="end")
    for r in rows:
        if r["key"] != key:
            continue
        name, shape, color = STYLE[int(r["noisy"])]
        px = xmap(MODELS.index(r["model"]) + .5 + OFFSET[r["part"], int(r["noisy"])])
        G.marker(svg, shape, px, ymap(float(r["accuracy"])), color,
                 f"{r['model']} {r['part']} {name}, key {key}: {float(r['accuracy']):.3f}")
    G.better_hint(svg, X, top, W, H, "right")
    return xmap, ymap


def main():
    rows = list(csv.DictReader(open(OUT / "controls.csv")))
    assert len(rows) == 80, len(rows)
    passing = {n: sum(float(r["accuracy"]) >= BAR for r in rows if int(r["noisy"]) == n) for n in (0, 1)}
    power = [all(float(r["accuracy"]) >= BAR for r in rows if (r["model"], r["key"]) == (m, k))
             for m in MODELS for k in ("one", "two")]
    svg = G.Svg(940)
    G.caption(svg, 16, 24, f"With gibbs_t1841, {sum(power)} of 20 letter-model and key pairs read all four controls",
              f"80 control runs, best-joint restart of 24. Clean passes {passing[0]} of 40, noisy {passing[1]} of 40. "
              "A pair has power when its four marks reach .80.")
    for i, (name, shape, color) in STYLE.items():
        G.marker(svg, shape, 770 + 80 * i, 62, color, name)
        svg.text(780 + 80 * i, 66, name, size=11, fill=G.INK)
    top = 88
    for key in ("one", "two"):
        xmap, ymap = panel(svg, top, key, rows)
        if key == "one":
            G.callout(svg, xmap(5.78), ymap(.203), "french B noisy .20", dx=-30, dy=26)
            G.callout(svg, xmap(8.64), ymap(.138), "hebrew B clean .14", dx=-40, dy=-52)
        top += H + 76
    height = G.footnote(svg, ["gibbs_t1841 at d9e18321", "T1820 schedule, seed 3", "T1806 letter score"],
                        "4 Fly.io sprites, AMD EPYC, 8 vCPUs, 16 GB each", [], top - 40, "https://github.com/nmoinvaz/voynich-log")
    (OUT / "t1842.svg").write_text(svg.finish(height))
    print(f"{'model':8} {'key':4} {'A':>6} {'B':>6} {'A noisy':>8} {'B noisy':>8}  power")
    for m in MODELS:
        for k in ("one", "two"):
            v = {(r["part"], int(r["noisy"])): float(r["accuracy"]) for r in rows if (r["model"], r["key"]) == (m, k)}
            print(f"{m:8} {k:4} {v['A', 0]:6.3f} {v['B', 0]:6.3f} {v['A', 1]:8.3f} {v['B', 1]:8.3f}  "
                  f"{'yes' if min(v.values()) >= BAR else 'no'}")


if __name__ == "__main__":
    main()
