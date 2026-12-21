"""T459: graph the positive control and save the planted texts. Usage: t459_graph.py REPO BIBLES WORK DL OUT"""
import json, random, sys
from itertools import combinations
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import data_graphs as g
import vx
from t130_133 import zl_lines
from t459_hands import page_info

repo, dl, out = Path(sys.argv[1]).resolve(), Path(sys.argv[4]), Path(sys.argv[5])
vx.setup(repo, dl)
res = json.load(open(out / "t459.json"))
rows = res["positive"]["rows"]

# planted text of the first draw, one file per fraction; same random order as the scoring run
info = page_info(repo / "voynich_20261028/data/ZL3b-n.txt")
lines = [(p, w) for _, p, w, _, _ in zl_lines(repo) if info[p]["section"] == "H" and info[p]["hand"] == "1"]
order = list(dict.fromkeys(p for p, _ in lines))
split = random.Random(1).sample(list(combinations(sorted({info[p]["quire"] for p in order}), 4)), 20)[0]
for row in rows[1:]:
    f, r = row["f"], random.Random(100)
    planted = [[["a" if s == "o" and info[p]["quire"] in split and r.random() < f else s for s in word] for word in ws]
               for p, ws in lines]
    with open(out / f"planted_{round(f * 100):02d}.lines.jsonl", "w") as fh:
        fh.writelines(json.dumps(x) + "\n" for x in planted)

svg = g.Svg(760)
g.caption(svg, 20, 24, "Planted spelling change: what the quire-block test can see",
          "Herbal, hand 1 only; 4 quires against 5 as pseudo-hands; 20 draws per step; exact p over 126 splits.")
x, y, w, h = 80, 90, 620, 300
labels = [f"{round(r['f'] * 100)}%" for r in rows]
xm, ym = g.axes(svg, x, y, w, h, (-0.5, 6.5), (0.005, 1.0, "log"), "share of o turned into a in the pseudo-hand",
                "p-value (log, lower is stronger)", xfmt=lambda v: "",
                yfmt=lambda v: f"{v:g}")
svg.line(x, ym(0.01), x + w, ym(0.01), g.WARN, 2)
svg.text(x + 6, ym(0.01) - 6, "p = .01", size=11, fill=g.WARN)
for i, row in enumerate(rows):
    svg.text(xm(i), y + h + 16, labels[i], size=11, anchor="middle", tabular=True)
    for k, p in enumerate(row["p"]):
        svg.add(f'<circle cx="{xm(i) + (k % 5 - 2) * 7:.1f}" cy="{ym(p):.1f}" r="3" fill="{g.SERIES[0]}" '
                f'fill-opacity="0.55"><title>{labels[i]} draw {k + 1}: p {p:.4f}</title></circle>')
    g.marker(svg, "diamond", xm(i), ym(row["median_p"]), g.SERIES[1], f"{labels[i]} median p {row['median_p']:.4f}")
    svg.text(xm(i), y - 6, f"{row['detected']}/20", size=11, fill=g.INK, anchor="middle", tabular=True)
g.legend(svg, x + w, 62, [("one draw", g.SERIES[0]), ("median", g.SERIES[1])])
g.callout(svg, xm(3), ym(rows[3]["median_p"]), "required step: 5%, missed", dx=-20, dy=60)
g.better_hint(svg, x, y, w, h, "right", label="stronger", reverse=True)
height = g.footnote(svg, ["scripts/t459_hands.py, ZL3b paragraph text, glyph-bigram Jensen-Shannon statistic",
                          "n/20 = draws reaching p < .01"], None, [], y + h + 50)
(out / "positive_control.svg").write_text(svg.finish(height))
for r in rows:
    print(f"{r['f']:.2f} {r['detected']}/20 {r['median_p']:.4f}")
