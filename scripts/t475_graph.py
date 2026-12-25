"""T475 control graph: z of each planted place for the true and the scrambled crib. Usage: t475_graph.py OUTDIR"""
import json, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import data_graphs as G

BAR = 3.5
od = Path(sys.argv[1])
rows = [json.loads(l) for l in open(od / "control.jsonl")]
z = {}
for v in ("true", "scrambled"):
    d = [r["score"] for r in rows if r["variant"] == v and r["role"] == "decoy" and r["score"] is not None]
    m, s = statistics.mean(d), statistics.stdev(d)
    for r in rows:
        if r["variant"] == v and r["role"] == "test":
            z[(v, int(r["label"].split()[1]))] = None if r["score"] is None else (r["score"] - m) / s
pages = sorted({p for _, p in z})
W, X, Y, PW, PH = 640, 70, 70, 540, 260
svg = G.Svg(W)
G.caption(svg, 16, 24, "Control: In nomine Domini amen planted at 9 Naibbe page starts",
          "z over 30 decoy pages, per place; inconsistent placements sit on the floor; bar z >= 3.5")
FLOOR = -4
xm, ym = G.axes(svg, X, Y, PW, PH, (0, len(pages) + 1), (FLOOR, 6), "planted page (sorted)", "crib z over decoys",
                xfmt=lambda v: "", yfmt=lambda v: f"{v:g}")
for i, p in enumerate(pages, 1): svg.text(xm(i), Y + PH + 15, str(p), size=11, anchor="middle", tabular=True)
svg.line(X, ym(BAR), X + PW, ym(BAR), G.WARN, 1.5)
svg.text(X + PW - 4, ym(BAR) - 5, "bar z = 3.5", size=11, fill=G.INK, anchor="end")
for k, (v, shape) in enumerate((("true", "circle"), ("scrambled", "square"))):
    for i, p in enumerate(pages, 1):
        val = z[(v, p)]
        dx = (-6 if v == "true" else 6)
        G.marker(svg, shape, xm(i) + dx, ym(FLOOR if val is None else val), G.SERIES[k],
                 f"{v} page {p}: " + ("inconsistent placement" if val is None else f"z {val:.2f}"))
G.legend(svg, X + PW, 50, [("true crib: 6 of 9 found", G.SERIES[0]), ("scrambled crib: 0 of 9 found", G.SERIES[1])])
G.callout(svg, xm(pages.index(66) + 1) - 6, ym(FLOOR), "page 66 inconsistent", dx=-40, dy=-30)
H = G.footnote(svg, ["T475 control, solver 73d38a1c, 128 restarts x 1M moves"], G.host_specs(),
               ["shared machine, load ~16-20"], Y + PH + 40, "https://github.com/nmoinvaz/voynich-log")
(od / "t475_control_z.svg").write_text(svg.finish(H))
print("| variant | " + " | ".join(f"p{p}" for p in pages) + " |\n|---|" + "---|" * len(pages))
for v in ("true", "scrambled"):
    print(f"| {v} | " + " | ".join("inc" if z[(v, p)] is None else f"{z[(v, p)]:.2f}" for p in pages) + " |")
