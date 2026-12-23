"""Draw each witness's share of moved later lines, T929 against the replay. Run from the worktree root."""
import csv
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def shares(folder):
    with (ROOT / folder / "summary.csv").open() as f:
        return {r["id"]: (int(r["moved"]), int(r["total"])) for r in csv.DictReader(f)}


old, new = shares("results/t929"), shares("results/t1134/replay")
order = sorted(new, key=lambda k: -new[k][0] / new[k][1])
W, x, y, w, row = 720, 76, 78, 590, 20
h = row * len(order)
svg = dg.Svg(W)
dg.caption(svg, 16, 22, "T929 replay: later lines whose first retained token moves",
           "Own interior vocabulary against T652's pooled one, 21 manuscripts, highest share first")
xm, _ = dg.axes(svg, x, y, w, h, (0, 10), (0, len(order)), "later lines that move (%)", "witness",
                xfmt=lambda v: f"{v:g}%", yfmt=lambda v: " " * 5)
limit = xm(5)
svg.line(limit, y, limit, y + h, dg.INK_SOFT, 1.5)
svg.text(limit, y - 6, "5% limit", size=10, anchor="middle")
print("witness  T929    replay")
for i, k in enumerate(order):
    a, b = (100 * m / n for m, n in (old[k], new[k]))
    gy = y + i * row
    svg.text(x - 8, gy + row / 2 + 4, k, size=11, fill=dg.INK, anchor="end")
    if b:
        svg.add(f'<path d="{dg.bar_path(x, gy + 4, xm(b) - x, 12)}" fill="{dg.SERIES[0]}">'
                f'<title>{k} replay: {new[k][0]} of {new[k][1]}, {b:.2f}%</title></path>')
    dg.marker(svg, "diamond", xm(a), gy + 10, dg.SERIES[1], f"{k} T929: {old[k][0]} of {old[k][1]}, {a:.2f}%")
    tx = xm(b) + 10
    if tx < limit + 12 and tx + 34 > limit:
        tx = limit + 13
    svg.text(tx, gy + 14, f"{b:.2f}%", size=10, tabular=True)
    print(f"{k:7} {a:5.2f}%  {b:5.2f}%")
top = order[0]
dg.callout(svg, xm(100 * new[top][0] / new[top][1]), y + 10, f"{top}: highest", dx=-10, dy=34)
i = order.index("H12")
dg.callout(svg, xm(100 * new["H12"][0] / new["H12"][1]), y + i * row + 10, "H12: 473 moves, 474 would still pass", dx=64, dy=22)
dg.legend(svg, x + w, y - 24, [("replay (bar)", dg.SERIES[0]), ("T929 (diamond)", dg.SERIES[1])])
height = dg.footnote(svg, ["scripts/t929_score.py, T929 at 91673f21 and replay at a2d9e741"], dg.host_specs(), [],
                     y + h + 36, "github.com/nmoinvaz/voynich-log")
(ROOT / "results/t1134/t1134.svg").write_text(svg.finish(height))
