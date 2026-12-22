"""Mark-after-mark share and word-initial share of the found mark classes. Usage: t480_graph.py RESULTSDIR"""
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as D  # noqa: E402

root = Path(sys.argv[1]) / "t480"
res = json.load(open(root / "t480.json"))
rows = [("Latin syllables (control)", res["control"]["Latin"]), ("Italian syllables (control)", res["control"]["Italian"]),
        ("Latin letters", res["negative"]["Latin"]), ("Italian letters", res["negative"]["Italian"]),
        ("Voynich A", res["voynich"]["A"]), ("Voynich B", res["voynich"]["B"])]
splits = (("S1", "S1: fewest mark-after-mark", "circle", D.SERIES[0]), ("S2", "S2: fewest not after a base", "diamond", D.SERIES[1]))
svg = D.Svg(900)
D.caption(svg, 16, 24, "Voynich mark classes start words, abugida marks never do (verdict: undecided)",
          "Best blind mark class (3-12 signs, 20-50% of tokens). Shares of mark tokens; true abugida marks score 0 on both. Lower is better.")
for i, (_, label, shape, color) in enumerate(splits):
    D.marker(svg, shape, 22 + 220 * i, 62, color, label); svg.text(32 + 220 * i, 66, label, size=11, fill=D.INK)
x, w, h = 200, 640, 200


def panel(y, key, hi, xlabel, refs):
    X, Y = D.axes(svg, x, y, w, h, (0, hi), (1, 6), xlabel, "text scored", xfmt=lambda v: f"{v:g}%",
                  yfmt=lambda v: rows[6 - int(v)][0])
    for value, dash, label in refs:
        svg.add(f'<line x1="{X(value):.1f}" y1="{y}" x2="{X(value):.1f}" y2="{y + h}" stroke="{D.INK}" stroke-width="1.5" stroke-dasharray="{dash}"/>')
        svg.text(X(value) + 3, y - 4, label, size=11, fill=D.INK)
    for n, (name, r) in enumerate(rows):
        for k, (s, _, shape, color) in enumerate(splits):
            v = 100 * r[s][key]
            D.marker(svg, shape, X(v), Y(6 - n) - 5 + 10 * k, color, f"{name}, {s}: {v:.2f}%")
    D.better_hint(svg, x, y, w, h, "axis", reverse=True)
    return X, Y


X, Y = panel(96, "mm", 6, "mark-after-mark share (% of mark tokens)", [(2, "6 4", "favored <= 2%"), (5, "2 3", "refuted >= 5% (S1)")])
D.callout(svg, X(100 * res["voynich"]["A"]["S1"]["mm"]), Y(2) - 5, "S1 is low, but so are plain Italian letters", dx=250, dy=-14)
X, Y = panel(370, "initial", 30, "mark tokens that start a word (% of mark tokens)", [(2, "6 4", "favored <= 2% (S2)")])
D.callout(svg, X(100 * res["voynich"]["B"]["S2"]["initial"]), Y(1) + 5, "Voynich marks often start words", dx=130, dy=-14)

print("| Text | S1 MM | S2 MM | S1 initial | S2 initial |\n|---|---:|---:|---:|---:|")
for name, r in rows: print(f"| {name} | " + " | ".join(f"{100 * r[s][k]:.2f}%" for k in ("mm", "initial") for s in ("S1", "S2")) + " |")
height = D.footnote(svg, ["scripts/t480_abugida.py; Bibles (first 60,000 words), ZL3b"], D.host_specs(), [], 370 + h + 50,
                    repo_url="github.com/nmoinvaz/voynich-log")
(root / "mark_share.svg").write_text(svg.finish(height))
