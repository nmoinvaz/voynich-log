"""T979 graph: one-off words in the top half against chance. Usage: t979_graph.py RESULTSDIR"""
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as D  # noqa: E402

out = Path(sys.argv[1])
gate, score = (json.loads((out / f"{n}.json").read_text()) for n in ("gate", "score"))
cells = score["cells"]
rows = [(f"Voynich {name}", [c], D.SERIES[0]) for name, c in cells.items()]
rows += [(name, t["stretches"], D.SERIES[-1]) for name, t in gate["natural"]["texts"].items()]
rows.append(("Timm (20)", list(gate["timm"]["texts"].values()), D.SERIES[1]))

values = [r["R"] for _, rs, _ in rows for r in rs]
lo, hi = min(.85, min(values) - .01), max(1.10, max(values) + .01)
x, y, w, step = 110, 84, 640, 32
h = step * len(rows)
svg = D.Svg(820)
D.caption(svg, 16, 24, "One-off words are not thinner at the top of a Voynich page",
          "R is one-off words in top-half lines over chance. Below 1, the top holds fewer. "
          "Whiskers are 95% of the chance range.")
X, _ = D.axes(svg, x, y, w, h, (lo, hi), (0, 1), "R (one-off words, top half / expected)",
              "text", xfmt=lambda v: f"{v:.2f}", yfmt=lambda v: "")
svg.parts.pop()
for v, label, dash in ((.93, "refute .93", "2 3"), (.95, "support .95", "2 3"), (1, "", None)):
    attr = f' stroke-dasharray="{dash}"' if dash else ""
    svg.add(f'<line x1="{X(v):.1f}" y1="{y}" x2="{X(v):.1f}" y2="{y + h}" stroke="{D.INK_SOFT}"{attr}/>')
    if label:
        svg.text(X(v) + (-3 if v < .94 else 3), y - 4, label, size=10, anchor="end" if v < .94 else "start")
print("| Row | R, mean | min | max | p |\n|---|---:|---:|---:|---:|")
for i, (name, rs, color) in enumerate(rows):
    cy = y + step * (i + .5)
    svg.text(x - 10, cy + 4, name, size=12, fill=D.INK, anchor="end")
    voynich = name.startswith("Voynich")
    if voynich:
        half = 1.96 * rs[0]["sd"] / rs[0]["E"]
        svg.line(X(1 - half), cy, X(1 + half), cy, D.INK_SOFT)
        for v in (1 - half, 1 + half):
            svg.line(X(v), cy - 6, X(v), cy + 6, D.INK_SOFT)
    for r in rs:
        svg.add(f'<circle cx="{X(r["R"]):.1f}" cy="{cy:.1f}" r="{5.5 if voynich else 3}" fill="{color}" '
                f'opacity="{1 if voynich else .6}"><title>{name}: R {r["R"]:.4f}, p {r["p"]:.4f}</title></circle>')
    if voynich:
        svg.text(X(rs[0]["R"]), cy - 9, f"{rs[0]['R']:.3f}", size=10, fill=D.INK, anchor="middle", tabular=True)
    vs = [r["R"] for r in rs]
    print(f"| {name} | {sum(vs) / len(vs):.4f} | {min(vs):.4f} | {max(vs):.4f} | "
          f"{rs[0]['p'] if voynich else ''} |")
for i, name in enumerate(cells):
    cy = y + step * (i + .5)
    planted = gate["readings"][name]["arms"]["plant"]["mean_R"]
    svg.add(f'<path d="M{X(planted):.1f} {cy - 6:.1f} l5 6 -5 6 -5 -6 z" fill="none" stroke="{D.SERIES[2]}" '
            f'stroke-width="1.5"><title>{name} with a 10% thinning planted: mean R {planted:.4f}</title></path>')
    print(f"| {name}, planted | {planted:.4f} | | | |")
D.legend(svg, x + w, 66, [("Voynich", D.SERIES[0]), ("10% plant, mean", D.SERIES[2]),
                         ("natural text, 10 stretches", D.SERIES[-1]), ("Timm generator", D.SERIES[1])])
D.better_hint(svg, x, y, w, h + 16, "below", label="thinner top", reverse=True)
height = D.footnote(svg, ["scripts/t979_run.py", "ZL3b-n and IT2a-n P loci, A and B pages",
                          "exact null within page and words per line",
                          "Bibles and Pliny poured into the ZL3b layout"], "", [], y + h + 66)
(out / "t979.svg").write_text(svg.finish(height))
