"""T630: same-opening O/E against lag 1-4 per language and illustration section, with shuffle and chain 95% bands.
Usage: python3 -I -B t630_graph.py RESULTS_DIR   (reads sections_A.json, sections_B.json; writes t630.svg)"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g  # noqa: E402

R = Path(sys.argv[1]); PW, PH, GX, GY, X0 = 205, 130, 62, 78, 62
data = {L: json.loads((R / f"sections_{L}.json").read_text()) for L in "AB"}
order = lambda L: ["all"] + sorted((s for s in data[L] if s not in ("all", "rest")), key=lambda s: -data[L][s]["pairs"][1]) + ["rest"]
panels = [(L, s) for L in "AB" for s in order(L)]
cols = 5; rows = -(-len(panels) // cols); W = X0 + cols * (PW + GX) - GX + 16
svg = g.Svg(W)
SH, CH = g.SERIES[0], g.SERIES[1]
svg.text(16, 24, "Does line i+2 repeat line i beyond what the line just above explains?", size=14, fill=g.INK, weight="bold")
svg.text(16, 42, "Same-opening O/E at lag 1-4 inside paragraphs; dots are the manuscript. Bands are 2.5-97.5 percent of 2,000 shuffles within page "
         "and 1,000 first-order chains fitted per section.", size=10)
g.legend(svg, W - 16, 62, [("shuffle band", SH), ("chain band", CH), ("manuscript", g.INK)])
LAGS = (1, 2, 3, 4)
for n, (L, s) in enumerate(panels):
    px = X0 + (n % cols) * (PW + GX); py = 108 + (n // cols) * (PH + GY); p = data[L][s]
    top = max(1.6, max(p["shuffle_hi"] + p["chain_hi"] + p["obs"]) * 1.05); lo = 0
    xm, ym = g.axes(svg, px, py, PW, PH, (0.5, 4.5), (lo, top), "lag (lines)", "O/E", xfmt=lambda v: str(int(v)) if v == int(v) else "", yfmt=lambda v: f"{v:g}")
    for key, col in (("shuffle", SH), ("chain", CH)):
        pts = [f"{xm(k):.1f},{ym(v):.1f}" for k, v in zip(LAGS, p[f"{key}_hi"])] + [f"{xm(k):.1f},{ym(v):.1f}" for k, v in zip(LAGS[::-1], p[f"{key}_lo"][::-1])]
        svg.add(f'<polygon points="{" ".join(pts)}" fill="{col}" fill-opacity="0.22" stroke="{col}" stroke-width="1"/>')
    svg.line(px, ym(1), px + PW, ym(1), g.INK_SOFT)
    svg.add(f'<polyline points="{" ".join(f"{xm(k):.1f},{ym(v):.1f}" for k, v in zip(LAGS, p["obs"]))}" fill="none" stroke="{g.INK}" stroke-width="1.2"/>')
    for k, v, hi in zip(LAGS, p["obs"], p["chain_p95"]):
        svg.add(f'<circle cx="{xm(k):.1f}" cy="{ym(v):.1f}" r="3.5" fill="{g.INK}"><title>{g.esc(f"{L} {s} lag {k}: O/E {v:.3f}, chain p95 {hi:.3f}")}</title></circle>')
    name = {"all": "all sections", "rest": "small sections pooled"}.get(s, f"section {s}")
    svg.text(px, py - 20, f"Language {L}, {name}", size=12, fill=g.INK)
    svg.text(px, py - 7, f"{p['pairs'][1]} lag-2 pairs", size=10)
bottom = 108 + rows * (PH + GY) - GY + 40
h = g.footnote(svg, ["ZL3b-n running-text lines", "scripts/t630_alternation.py, t630_sections.py, seed 630"], g.host_specs(),
               ["small sections hold few pairs: wide bands", "lag 2 is the registered test, lags 1, 3, 4 are exploratory"], bottom)
(R / "t630.svg").write_text(svg.finish(h)); print("wrote", R / "t630.svg")
