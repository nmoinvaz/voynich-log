"""T1831: results/t1831/share.svg, the lexicon share of every run by letter model.

Usage (python3.14 -B -s):  t1831_graph.py [DIR]   (DIR holds manuscript.csv, decoys.csv and controls.csv)"""
import csv, sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "results/t1831")


def read(name):
    with open(out / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


cells, decoys, controls = read("manuscript.csv"), read("decoys.csv"), read("controls.csv")
models = ("latin", "herbal", "italian", "german", "czech", "french", "spanish", "greek", "hebrew", "coptic")
series = [("planted control, clean", g.SERIES[2], "diamond", [r for r in controls if r["noisy"] == "0"], -11),
          ("manuscript", g.SERIES[0], "circle", cells, 0),
          ("decoy (shuffled or generated)", g.SERIES[-1], "square", decoys, 11)]
ahead = sum(r["S1"] == "True" for r in cells)

svg = g.Svg(820)
svg.text(18, 26, f"{ahead} of {len(cells)} manuscript cells beat every decoy of their letter model by .15", 17, g.INK,
         weight="bold")
svg.text(18, 48, "Share of the decoded letters that reads as lexicon words, one mark per solver run.")
svg.text(18, 66, "A bar marks the best decoy of the letter model plus .15, which a manuscript cell has to reach.")
left, top, width, height, row = 108, 104, 672, 46 * len(models), 46
high = max(float(r["share"]) for _, _, _, rows, _ in series for r in rows)
bars = {m: max(float(r["share"]) for r in decoys if r["model"] == m) + .15 for m in models}
right = min(1.0, (int(max(high, max(bars.values())) * 10) + 1) / 10)
xmap, _ = g.axes(svg, left, top, width, height, (0, right), (0, len(models)), "lexicon share of the letters",
                 "letter model", xfmt=lambda v: f"{v:.1f}", yfmt=lambda v: " " * 9)  # keeps the title clear of the row names
for i, model in enumerate(models):
    middle = top + (i + .5) * row
    if i:
        svg.line(left, top + i * row, left + width, top + i * row, g.GRID, 1)
    svg.text(left - 8, middle + 4, model, size=11, fill=g.INK, anchor="end")
    svg.line(xmap(bars[model]), middle - 9, xmap(bars[model]), middle + 9, g.INK, 2)
    for name, color, shape, rows, dy in series:
        for r in rows:
            if r["model"] == model:
                g.marker(svg, shape, xmap(float(r["share"])), middle + dy, color,
                         f"{r['run_id']}: share {float(r['share']):.3f}")
best = max(cells, key=lambda r: float(r["share"]) - bars[r["model"]])
g.callout(svg, xmap(float(best["share"])), top + (models.index(best["model"]) + .5) * row,
          f"nearest its bar: {best['model']}, {float(best['share']):.3f} against {bars[best['model']]:.3f}", 30, -20)
g.legend(svg, left + width, 92, [(name, color) for name, color, _, _, _ in series])
bottom = g.footnote(svg, ["T1802 consensus text", "T1820 decode window solved on 4 Fly sprites",
                                       "scored by t1831_score.py", "Python 3.14"], g.host_specs(), [],
                    top + height + 40, "https://github.com/nmoinvaz/voynich-log")
(out / "share.svg").write_text(svg.finish(bottom))

print("| Letter model | Control shares, clean | Highest manuscript share | Highest decoy share | Bar |\n"
      "|---|---:|---:|---:|---:|")
for m in models:
    ctl = [float(r["share"]) for r in controls if r["model"] == m and r["noisy"] == "0"]
    top_cell = max(float(r["share"]) for r in cells if r["model"] == m)
    top_decoy = bars[m] - .15
    print(f"| {m} | {min(ctl):.3f} to {max(ctl):.3f} | {top_cell:.3f} | {top_decoy:.3f} | {bars[m]:.3f} |")
