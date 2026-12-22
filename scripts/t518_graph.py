"""Regular token share per model and section, Voynich marked. Usage: t518_graph.py RESULTSDIR"""
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as D  # noqa: E402

out = Path(sys.argv[1])
res = json.load(open(out / "t518.json"))
ORDER = ["T503", "T509", "T466 Latin", "T466 Italian", "T515", "Timm", "Naibbe q0 Latin", "Naibbe q0 Italian", "Naibbe archive"]
SHORT = ["T503", "T509", "T466 La", "T466 It", "T515", "Timm", "Naib. La", "Naib. It", "Naib. arch."]
svg = D.Svg(860)
x, w, h = 70, 750, 230
D.caption(svg, 16, 24, "Share of word tokens that fit Zattera's slot grammar",
          "Dot = median over seeds, bar = range. Dashed line = Voynich at the model's token count, band = 5 points either side.")


def panel(y, L):
    svg.text(x, y - 10, f"Currier {L} layout", size=12, fill=D.INK)
    _, Y = D.axes(svg, x, y, w, h, (0, 0), (70, 100), "model", "regular tokens (%)", xfmt=lambda v: "")
    rows = {r["model"]: r for r in res["rows"] if r["L"] == L}
    for i, (m, short) in enumerate(zip(ORDER, SHORT)):
        cx = x + w * (i + .5) / len(ORDER)
        svg.text(cx, y + h + 15, short, size=11, anchor="middle")
        r = rows.get(m)
        if not r:
            svg.text(cx, y + h - 8, "no text", size=10, anchor="middle"); continue
        v, got = r["v"]["tok_R"], r["med"]["tok_R"]
        svg.add(f'<rect x="{cx - 30:.1f}" y="{Y(v + 5):.1f}" width="60" height="{Y(v - 5) - Y(v + 5):.1f}" '
                f'fill="{D.INK_SOFT}" opacity="0.12"/>')
        svg.add(f'<line x1="{cx - 30:.1f}" y1="{Y(v):.1f}" x2="{cx + 30:.1f}" y2="{Y(v):.1f}" stroke="{D.INK}" '
                f'stroke-width="1.5" stroke-dasharray="5 3"/>')
        seeds = [s["tok_R"] for s in r["seeds"]]
        color = D.SERIES[1] if abs(r["gap"]) > 5 else D.SERIES[0]
        svg.line(cx, Y(min(seeds)), cx, Y(max(seeds)), color, 2)
        D.marker(svg, "circle", cx, Y(got), color, f"{m} {L}: {got:.1f}% against {v:.1f}%")
        svg.text(cx + 9, Y(got) + 4, f"{r['gap']:+.1f}", size=10, fill=D.INK, tabular=True)
    print(L, {m: round(rows[m]["med"]["tok_R"], 1) for m in ORDER if m in rows})


panel(96, "A")
panel(96 + h + 76, "B")
for lx, label, color in ((560, "within 5 points", D.SERIES[0]), (680, "more than 5 points off", D.SERIES[1])):
    D.marker(svg, "circle", lx, 62, color, label); svg.text(lx + 10, 66, label, size=11, fill=D.INK)
bottom = 96 + 2 * h + 76 + 34
height = D.footnote(svg, ["scripts/t518_slot_target.py", "grammar: Zattera v4j (T463)", "ZL3b paragraphs"], "", [], bottom)
(out / "t518.svg").write_text(svg.finish(height))
