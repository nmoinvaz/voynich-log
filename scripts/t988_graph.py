"""T988 graph: how strongly common words lean early or late in a paragraph. Usage: t988_graph.py RESULTSDIR"""
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as D  # noqa: E402

out = Path(sys.argv[1])
gate, score = (json.loads((out / f"{n}.json").read_text()) for n in ("gate", "score"))
readings = score["readings"]

rows = []
for name in ("ZL3b", "IT2a"):
    cell = readings[name]
    g = gate["readings"][name]
    rows.append((f"Voynich {name}", [cell], D.SERIES[0]))
    rows.append((f"{name} with plant", [{"R": v} for v in g["arms"]["plant"]["R"]], D.SERIES[2]))
zl = gate["readings"]["ZL3b"]
rows.append(("Dioscorides entries", zl["dioscorides"]["draws"], D.SERIES[1]))
rows.append(("running Bibles", [r for rs in zl["natural"]["texts"].values() for r in rs], D.SERIES[-1]))
rows.append(("Timm generator", list(zl["timm"]["texts"].values()), D.SERIES[-1]))

values = [r["R"] for _, rs, _ in rows for r in rs]
lo, hi = min(.8, min(values) - .03), max(values) + .08
x, y, w, step = 150, 84, 600, 34
h = step * len(rows)
svg = D.Svg(820)
lean = {"supported": "Common words lean early or late inside Voynich paragraphs",
        "refuted": "No entry-like order of common words inside Voynich paragraphs",
        "undecided": "Whether common words lean in Voynich paragraphs is undecided"}
D.caption(svg, 16, 24, lean[score["verdict"]],
          "R is the mean squared lean of each common word. A tick marks the value a planted lean rarely falls below.")
X, _ = D.axes(svg, x, y, w, h, (lo, hi), (0, 1), "R (lean within the paragraph; 1 is chance)",
              "text", xfmt=lambda v: f"{v:.1f}", yfmt=lambda v: "")
svg.parts.pop()
D.better_hint(svg, x, y, w, h + 30, "below", label="stronger lean")
svg.add(f'<line x1="{X(1):.1f}" y1="{y}" x2="{X(1):.1f}" y2="{y + h}" stroke="{D.INK_SOFT}"/>')
svg.text(X(1) + 3, y - 4, "chance", size=10)
print("| Row | n | R, median | min | max |\n|---|---:|---:|---:|---:|")
for i, (name, rs, color) in enumerate(rows):
    cy = y + step * (i + .5)
    svg.text(x - 10, cy + 4, name, size=12, fill=D.INK, anchor="end")
    single = len(rs) == 1
    for r in rs:
        svg.add(f'<circle cx="{X(r["R"]):.1f}" cy="{cy:.1f}" r="{5.5 if single else 3}" fill="{color}" '
                f'opacity="{1 if single else .45}"><title>{name}: R {r["R"]:.4f}</title></circle>')
    if single:
        svg.text(X(rs[0]["R"]), cy - 9, f"{rs[0]['R']:.3f}", size=10, fill=D.INK, anchor="middle", tabular=True)
        cut = rs[0]["planted_q05"]
        svg.line(X(cut), cy - 11, X(cut), cy + 11, D.INK)
    vs = sorted(r["R"] for r in rs)
    median = (vs[(len(vs) - 1) // 2] + vs[len(vs) // 2]) / 2
    print(f"| {name} | {len(vs)} | {median:.3f} | {vs[0]:.3f} | {vs[-1]:.3f} |")
D.legend(svg, x + w, 66, [("Voynich", D.SERIES[0]), ("planted copies", D.SERIES[2]),
                         ("Dioscorides", D.SERIES[1]), ("no entry order", D.SERIES[-1])])
height = D.footnote(svg, ["scripts/t988_run.py", "ZL3b-n and IT2a-n paragraph lines, A and B",
                          "controls in the ZL3b paragraph shapes"], "", [], y + h + 66)
(out / "t988.svg").write_text(svg.finish(height))
