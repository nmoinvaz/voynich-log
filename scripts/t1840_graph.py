"""One grid: per trait, whether T535 and the combined scribe fall in the manuscript's band, A and B.
Usage: t1840_graph.py"""
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

root = Path(__file__).resolve().parents[1] / "results/t1840"
data = json.loads((root / "t1840.json").read_text())
judged = data["judged"]

FITTED_12 = 12
names = [r["trait"] for r in judged["B"]["traits"]]
groups = [("The 12 traits of T448's scorecard", list(range(FITTED_12))),
          ("Other traits a later piece was fitted to",
           [i for i in range(FITTED_12, 26) if not judged["B"]["traits"][i]["unfitted"]]),
          ("Traits no later piece was fitted to", [i for i, r in enumerate(judged["B"]["traits"]) if r["unfitted"]])]
assert sorted(i for _, ix in groups for i in ix) == list(range(26))

LABEL_W, CELL_W, CELL_H, GAP = 268, 84, 20, 22
X0 = 16 + LABEL_W
cols = [("B", "t535"), ("B", "combined"), ("A", "t535"), ("A", "combined")]
colx = [X0, X0 + CELL_W, X0 + 2 * CELL_W + GAP, X0 + 3 * CELL_W + GAP]
width = colx[-1] + CELL_W + 16
SCRIBE = {"t535": "T535", "combined": "Combined"}

svg = g.Svg(width)
svg.text(16, 26, "The combined scribe gets one or two more traits in band than T535", 15, g.INK, weight="bold")
svg.text(16, 45, "Seeds 720 to 724. Each cell is the number of 5 seeds inside the manuscript's band.")
g.segment(svg, 16, 48, 56, 14, g.SERIES[0], "in band", ["3/5"])
svg.text(52, 67, "in band (3 seeds or more)", 11)
g.segment(svg, 222, 254, 56, 14, g.SURFACE, "out of band", ["2/5"], ink=g.INK_SOFT, stroke=g.GRID)
svg.text(258, 67, "out of band", 11)

top = 96
for L, i in (("B", 0), ("A", 2)):
    svg.text(colx[i] + CELL_W - 1, top, f"Currier {L}", 12, g.INK, "middle", "bold")
for (L, a), x in zip(cols, colx):
    svg.text(x + CELL_W / 2 - 1, top + 18, SCRIBE[a], 11, g.INK, "middle")


def count(L, a, ix):
    return sum(judged[L]["traits"][i][a]["in_band"] for i in ix)


y = top + 28
print("| Trait | B T535 | B Combined | A T535 | A Combined |\n|---|---:|---:|---:|---:|")
for title, ix in groups:
    svg.line(16, y + 2, width - 16, y + 2, g.GRID)
    svg.text(16, y + 19, title, 12, g.INK, weight="bold")
    for (L, a), x in zip(cols, colx):
        svg.text(x + CELL_W / 2 - 1, y + 19, f"{count(L, a, ix)} of {len(ix)}", 12, g.INK, "middle", "bold", True)
    y += 28
    for i in ix:
        svg.text(X0 - 10, y + 14, names[i], 11, g.INK, "end")
        seeds = []
        for (L, a), x in zip(cols, colx):
            r = judged[L]["traits"][i]
            n, ok = r[a]["seeds_in_band"], r[a]["in_band"]
            tip = f"{names[i]}, Currier {L}, {SCRIBE[a]}: {r[a]['text']}; manuscript {r['manuscript']}; {n} of 5 seeds in band"
            g.segment(svg, x, x + CELL_W, y, CELL_H - 2, g.SERIES[0] if ok else g.SURFACE, tip, [f"{n}/5"],
                      ink=g.FILL_INK if ok else g.INK_SOFT, stroke=None if ok else g.GRID)
            seeds.append(f"{n}/5" + ("" if ok else " out"))
        print(f"| {names[i]} | {' | '.join(seeds)} |")
        y += CELL_H
    y += 4

svg.line(16, y + 2, width - 16, y + 2, g.INK_SOFT)
svg.text(16, y + 20, "All 26 traits", 12, g.INK, weight="bold")
for (L, a), x in zip(cols, colx):
    total = count(L, a, range(26))
    assert total == judged[L]["count"][a]["all"]
    svg.text(x + CELL_W / 2 - 1, y + 20, f"{total} of 26", 13, g.INK, "middle", "bold", True)
    print(f"total {L} {a}: {total}")

height = g.footnote(svg, ["T535: scripts/t535_combined_edge.py", "Combined: scripts/t1840_scribe.py at c3c05048"],
                    g.host_specs(), [], y + 30, "https://github.com/nmoinvaz/voynich-log")
(root / "t1840.svg").write_text(svg.finish(height))
