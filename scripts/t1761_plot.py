"""Draw results/t1761/t1761.svg: each manuscript's mean z1 x z2 against its own null."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import data_graphs as g  # noqa: E402

OUT = ROOT / "results" / "t1761"
WIDTH, LEFT, TOP, PLOT, HEIGHT = 720, 72, 80, 580, 340
# label offsets that keep neighboring points apart
PLACE = {"H11": (-9, -5, "end"), "H1": (9, -5, "start"), "H4": (9, -3, "start"), "H9": (-9, 4, "end"),
         "H3": (9, 4, "start")}


def main():
    score = json.loads((OUT / "score.json").read_text(encoding="utf-8"))
    pooled, each = score["deciding"], score["not_deciding"]["per_manuscript"]
    rows = [(k, v) for k, v in each.items() if v["p"] is not None] + [("pooled", pooled)]

    svg = g.Svg(WIDTH)
    g.caption(svg, 16, 24, "A scribe's page that abbreviates one set of words more does so for the other",
              f"Mean product of the two sets' page z. Pooled: {pooled['mean_product']:.3f}, null maximum "
              f"{pooled['null_max']:.3f} of 10,000, p .0001. D4 has 1 page and is left out.")
    x, y = g.axes(svg, LEFT, TOP, PLOT, HEIGHT, (12, 2000, "log"), (-0.5, 2.5),
                  "scored pages (log scale)", "mean product of z1 and z2",
                  xfmt=lambda v: f"{v:,.0f}", yfmt=lambda v: f"{v:g}")
    svg.line(LEFT, y(0), LEFT + PLOT, y(0), g.INK_SOFT)
    g.legend(svg, LEFT + PLOT, TOP - 12,
             [("observed", g.SERIES[0]), ("null 95th percentile", g.SERIES[-1])])
    print(f"{'ID':>7} {'pages':>6} {'mean':>7} {'q95':>6} {'p':>8}")
    for key, v in rows:
        px, seen, bar = x(v["pages"]), v["mean_product"], v["null_q95"]
        svg.line(px, y(seen), px, y(bar), g.GRID, 2)
        g.marker(svg, "diamond", px, y(bar), g.SERIES[-1], f"{key}: null 95th percentile {bar:.3f}")
        g.marker(svg, "circle", px, y(seen), g.SERIES[0],
                 f"{key}: {seen:.3f} on {v['pages']:,} pages, p {v['p']:.4f}")
        if key != "pooled":
            dx, dy, anchor = PLACE.get(key, (9, 4, "start"))
            svg.text(px + dx, y(seen) + dy, key, size=11, fill=g.INK, anchor=anchor)
        print(f"{key:>7} {v['pages']:6} {seen:7.3f} {bar:6.3f} {v['p']:8.4f}")
    g.callout(svg, x(pooled["pages"]), y(pooled["mean_product"]), "pooled, decides", dx=-24, dy=-44)
    g.better_hint(svg, LEFT, TOP, PLOT, HEIGHT, "right", label="more shared")
    total = g.footnote(svg, ["scripts/t1761.py, t1761_plot.py", "T1752's 11 scribal manuscripts"],
                       g.host_specs(), [], TOP + HEIGHT + 34,
                       repo_url="https://github.com/nmoinvaz/voynich-log")
    (OUT / "t1761.svg").write_text(svg.finish(total), encoding="utf-8")


if __name__ == "__main__":
    main()
