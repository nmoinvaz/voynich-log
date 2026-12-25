"""T1808: draw results/t1808/margins.svg from check.jsonl (folded spelling)."""
import json
from pathlib import Path

import data_graphs as G

OUT = Path(__file__).resolve().parent.parent / "results/t1808"
rows = [json.loads(x) for x in (OUT / "check.jsonl").read_text().splitlines()]
series = [("herbal held-out", "herbal", "circle", G.SERIES[0]), ("Bible held-out", "bible", "square", G.SERIES[1])]
svg = G.Svg(720)
G.caption(svg, 16, 24, "Domain model's gain over the Bible model, by order",
          "Bible minus domain cross-entropy, v written as u. Above zero the domain model predicts the text better. Bar: +.05 on herbal.")
x, y, w, h = 70, 78, 540, 300
xm, ym = G.axes(svg, x, y, w, h, (2.6, 5.4), (-1.3, 1.1), "letter model order", "gain (bits per letter)",
                xfmt=lambda v: f"{v:g}" if v in (3, 4, 5) else "", yfmt=lambda v: f"{v:+.1f}")
svg.line(x, ym(.05), x + w, ym(.05), G.INK_SOFT)
svg.text(x + w - 4, ym(.05) - 5, "bar +.05", size=10, anchor="end")
for label, name, shape, color in series:
    pts = [(r["order"], r["margin"]) for r in rows if r["spelling"] == "folded" and r["text"] == name]
    for a, b in zip(pts, pts[1:]):
        svg.line(xm(a[0]), ym(a[1]), xm(b[0]), ym(b[1]), color, 2)
    for order, m in pts:
        G.marker(svg, shape, xm(order), ym(m), color, f"{label}, order {order}: {m:+.3f}")
        svg.text(xm(order) + 10, ym(m) + 4, f"{m:+.3f}", size=11)
        print(label, order, f"{m:+.4f}")
G.legend(svg, x + w, y - 8, [(s[0], s[3]) for s in series])
G.better_hint(svg, x, y, w, h, "right")
(OUT / "margins.svg").write_text(svg.finish(G.footnote(svg, ["scripts/t1808_eval.py check"], G.host_specs(), [], y + h + 24,
                                                     "github.com/nmoinvaz/voynich-log")))
