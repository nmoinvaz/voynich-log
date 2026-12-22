"""T942: E_first and E_last (one-off word share at line edges minus length expectation) per cell against Bible stretches and medieval witnesses. Usage: t942_graph.py RESULTSDIR"""
import csv, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as D  # noqa: E402

def quant(v, f):
    x = f * (len(v) - 1); i = int(x); return v[i] + (v[min(i + 1, len(v) - 1)] - v[i]) * (x - i)


out = Path(sys.argv[1]); rd = lambda n: list(csv.DictReader(open(out / n)))
sc = rd("scores.csv"); st = [r for r in rd("controls_stretches.csv") if int(r["pos"]) % 2 == 0]; med = [r for r in rd("medieval.csv") if int(r["lines_first_ok"]) >= 1000 and int(r["lines_last_ok"]) >= 1000]
cells = ["ZL3b-B", "IT2a-B", "ZL3b-A", "IT2a-A"]
svg = D.Svg(860)
D.caption(svg, 16, 24, "B's one-off words crowd both line edges beyond the wrapped-Bible range; medieval lines share the last-word excess",
          "E = share of line-first (or line-last) words that are one-offs, minus the share their length predicts. Gray bar = middle 90% of 57 wrapped Bible stretches, ticks = min and max. Dots = cells; small dots = 15 medieval manuscripts with 1,000+ lines.")
x, y, w, step = 130, 84, 700, 31
rows = [(s, c) for s in ("first", "last") for c in cells + ["medieval"]]
h = step * (len(rows) + 1)
X, _ = D.axes(svg, x, y, w, h, (-.06, .13), (0, 0), "E (0 = word-length expectation; positive = more one-offs)", "text", xfmt=lambda v: f"{v:.2f}", yfmt=lambda v: "")
svg.parts.pop()
svg.add(f'<line x1="{X(0):.1f}" y1="{y}" x2="{X(0):.1f}" y2="{y + h}" stroke="{D.INK}" stroke-width="1.5"/>')
print("| Cell | stat | E | null sd | Bible min / 5% / 50% / 95% / max | call |\n|---|---|---|---|---|---|")
for i, (s, cn) in enumerate(rows):
    cy = y + step * (i + .5 + (i >= len(cells) + 1)); svg.text(x - 10, cy + 4, f"{s} · {cn}", size=12, fill=D.INK, anchor="end")
    if cn == "medieval":
        for r in med:
            v = float(r["E_" + s]); svg.add(f'<circle cx="{X(v):.1f}" cy="{cy:.1f}" r="3" fill="{D.SERIES[2]}" opacity=".7"><title>{r["witness"]}: E {v:.3f}</title></circle>')
        continue
    b = sorted(float(r["E"]) for r in st if r["cell"] == cn and r["stat"] == s); q = lambda f: quant(b, f)
    svg.add(f'<rect x="{X(q(.05)):.1f}" y="{cy - 3:.1f}" width="{X(q(.95)) - X(q(.05)):.1f}" height="6" fill="{D.SERIES[-1]}" opacity=".45"><title>Bible {cn} {s}: 5% {q(.05):.3f}, 95% {q(.95):.3f}</title></rect>')
    for v_, nm in ((b[0], "minimum"), (b[-1], "maximum")):
        svg.add(f'<line x1="{X(v_):.1f}" y1="{cy - 7:.1f}" x2="{X(v_):.1f}" y2="{cy + 7:.1f}" stroke="{D.SERIES[-1]}" stroke-width="2"><title>Bible {nm} {v_:.3f}</title></line>')
    r = next(r for r in sc if r["cell"] == cn and r["stat"] == s); v = float(r["E"]); col = D.SERIES[0] if cn.endswith("B") else D.SERIES[1]
    svg.add(f'<circle cx="{X(v):.1f}" cy="{cy:.1f}" r="5" fill="{col}"><title>{cn} {s}: E {v:.4f}, null sd {r["null_sd"]}</title></circle>')
    print(f"| {cn} | {s} | {v:.4f} | {r['null_sd']} | {b[0]:.4f} / {q(.05):.4f} / {q(.5):.4f} / {q(.95):.4f} / {b[-1]:.4f} | {r['call']} |")
D.legend(svg, x + w, 66, [("B cells", D.SERIES[0]), ("A cells", D.SERIES[1]), ("Medieval", D.SERIES[2]), ("Bible 5 to 95%", D.SERIES[-1])])
D.callout(svg, X(.1125), y + step * 6.5, "ZL3b-B last +.113", dx=-80, dy=-24)
height = D.footnote(svg, ["scripts/t942_hapax.py, scripts/t942_medieval.py", "ZL3b-n and IT2a-n P lines of 3+ words, within-page shuffle, 1,000 shuffles", "Bible stretches wrapped to each cell's line lengths; medieval from the T652 sources (202 hashes recorded)"], "", [], y + h + 44)
(out / "t942.svg").write_text(svg.finish(height))
