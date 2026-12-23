"""Drift p of the three moved cells over 50 hash seeds, with T450's and the replay's value marked.
Writes results/t1137/drift_p_seeds.svg. Usage: t1137_graph.py (from the repo root)"""
import csv, json, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import data_graphs as G  # noqa: E402

D = Path("results/t1137")
rows = list(csv.DictReader(open(D / "hashseed.csv")))
old, new = ({L: json.load(open(Path(d) / f"res_{L}.json")) for L in "AB"} for d in ("results/t450", D / "replay"))
CELLS = [("A", "TableSeq"), ("A", "TableRand"), ("B", "FigRand")]
W, PW, PH, TOP = 900, 210, 200, 108
svg = G.Svg(W)
svg.text(16, 24, "T1137: the three T450 cells that moved are hash-seed draws", size=15, fill=G.INK, weight="bold")
svg.text(16, 42, "Drift p of each text under PYTHONHASHSEED 1 to 50. All three are far from the drift rule (rho >= .1 and p < .01).", size=11)
G.legend(svg, W - 16, 62, [("seeds", G.SERIES[9]), ("T450's value", G.SERIES[0]), ("replay's value", G.SERIES[1])])
for i, (L, c) in enumerate(CELLS):
    x = 68 + i * 290
    n = Counter(round(float(r["p"]), 3) for r in rows if (r["layout"], r["text"]) == (L, c))
    a, b = round(old[L][c]["drift"][1], 3), round(new[L][c]["drift"][1], 3)
    lo, hi = min(n) - .004, max(n) + .004
    svg.text(x, TOP - 14, f"{c}, layout {L}", size=12, fill=G.INK)
    xm, ym = G.axes(svg, x, TOP, PW, PH, (lo, hi), (0, 45), "drift p (200 permutations)", "seeds (of 50)",
                    xfmt=lambda v: f"{v:.3f}", yfmt=lambda v: f"{v:g}")
    bw = min(16, PW / ((hi - lo) / .005) * .6)
    for p, k in sorted(n.items()):
        color = G.SERIES[0] if p == a else G.SERIES[1] if p == b else G.SERIES[9]
        svg.add(f'<rect x="{xm(p) - bw / 2:.1f}" y="{ym(k):.1f}" width="{bw:.1f}" height="{ym(0) - ym(k):.1f}" '
                f'fill="{color}"><title>p {p:.3f}: {k} seeds</title></rect>')
        svg.text(xm(p), ym(k) - 4, str(k), size=10, anchor="middle", tabular=True)
    print(L, c, "T450", a, "replay", b, "seeds", dict(sorted(n.items())))
G.better_arrow(svg, 148, 66, 68, 66, label="more drift")
h = G.footnote(svg, ["scripts/t1137_hashseed.py, python 3.14.10", "T450: results/t450/res_*.json (x86 Linux sprite)",
                     "replay: results/t1137/replay, seed unknown (-I)"], G.host_specs(), [], TOP + PH + 52,
               "https://github.com/nmoinvaz/voynich-log")
(D / "drift_p_seeds.svg").write_text(svg.finish(h))
