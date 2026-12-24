"""Draw results/t1752/t1752.svg from the committed score."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import data_graphs as g  # noqa: E402

OUT = ROOT / "results" / "t1752"
WIDTH, LEFT, TOP, PLOT, ROW = 820, 230, 92, 490, 24
LO, HI = 0.005, 200


def main():
    data = json.loads((OUT / "score.json").read_text(encoding="utf-8"))
    deciding, side = data["deciding"], data["not_deciding"]
    pooled = [("all 11 manuscripts (decides)", deciding),
              ("without H1", side["without_one_manuscript"]["H1"]),
              ("Herne, scribe and work held", side["herne_scribe_and_work_held"]),
              ("Herne, hand-made pages", side["herne_hand_made_pages"]),
              ("Herne, machine-read pages", side["herne_htr_pages"])]
    each = sorted(side["per_manuscript"].items(), key=lambda kv: -kv[1]["mean_product"])
    rows = pooled + [None] + [(k, v) for k, v in each]
    height = ROW * len(rows)

    svg = g.Svg(WIDTH)
    g.caption(svg, 16, 24, "Scribes' consecutive pages lean alike in how much they abbreviate",
              "Mean product of consecutive pages' z, against the 99th percentile of 10,000 page "
              "orders within each manuscript.")
    g.legend(svg, LEFT + PLOT, TOP - 20, (("p below .01", g.SERIES[0]), ("p .01 or more", g.SERIES[-1])))
    x = g.Axis(LO, HI, LEFT, LEFT + PLOT, log=True)
    for v in (0.01, 0.1, 1, 10, 100):
        svg.line(x(v), TOP, x(v), TOP + height, g.GRID)
        svg.text(x(v), TOP + height + 15, f"{v:g}", size=11, anchor="middle", tabular=True)
    svg.line(LEFT, TOP + height, LEFT + PLOT, TOP + height, g.INK_SOFT)
    svg.text(LEFT + PLOT / 2, TOP + height + 34, "mean product of consecutive pages' z (log scale)",
             size=12, fill=g.INK, anchor="middle")

    print(f"{'reading':30} {'pairs':>5} {'mean_product':>12} {'null_q99':>9} {'p':>7}")
    for i, row in enumerate(rows):
        cy = TOP + ROW * i + ROW / 2
        if row is None:
            svg.line(16, cy, LEFT + PLOT, cy, g.INK_SOFT)
            continue
        name, v = row
        print(f"{name:30} {v['consecutive_pairs']:5} {v['mean_product']:12.4f} {v['null_q99']:9.4f} "
              f"{v['p']:7.4f}")
        svg.text(LEFT - 10, cy + 4, f"{name}, {v['consecutive_pairs']:,} pairs", size=11, fill=g.INK,
                 anchor="end", tabular=True)
        q99 = x(v["null_q99"])
        svg.line(q99, cy - 8, q99, cy + 8, g.INK, 2)
        g.marker(svg, "circle", x(v["mean_product"]), cy,
                 g.SERIES[0] if v["p"] < 0.01 else g.SERIES[-1],
                 f"{name}: {v['mean_product']:.3f}, null q99 {v['null_q99']:.3f}, p {v['p']:.4f}")
    h1 = side["per_manuscript"]["H1"]
    g.callout(svg, x(h1["mean_product"]), TOP + ROW * rows.index(("H1", h1)) + ROW / 2,
              "H1: one change of scribe and work", dx=-60, dy=-14)
    bar_y = TOP + ROW * rows.index(None) + ROW / 2
    svg.text(x(deciding["null_q99"]) + 8, TOP + ROW / 2 + 4, "| = null q99", size=11, fill=g.INK)
    svg.text(LEFT + PLOT, bar_y - 5, "each manuscript alone, below", size=11, anchor="end")
    g.better_hint(svg, LEFT, TOP, PLOT, height, "axis", label="alike")
    total = g.footnote(svg, ["scripts/t1752_pool.py 25e4c674", "Herne and Berlin manuscripts"],
                       g.host_specs(), ["H1 holds 80% of the pooled sum of products"],
                       TOP + height + 34, repo_url="https://github.com/nmoinvaz/voynich-log")
    (OUT / "t1752.svg").write_text(svg.finish(total), encoding="utf-8")


if __name__ == "__main__":
    main()
