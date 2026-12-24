"""Plot each qualifying manuscript's D against its own null."""
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

OUT = Path(__file__).resolve().parents[1] / "results/t1616"
NAMES = {"SBB_PK_Hdschr25": "Hdschr25", "LaurentianusPluteus53.08": "Plut. 53.08",
         "LaurentianusPluteus33.31": "Plut. 33.31"}
ZL3B = (("ch / sh", 0.0542, 0.0186), ("o / qo", 0.0335, 0.0169), ("t / k", 0.0389, 0.0187))

rows = [r for r in json.loads((OUT / "score.json").read_text())["rows"] if r["qualifies"]]
groups = [(name, sorted((r for r in rows if r["language"] == name), key=lambda r: -r["main"]["d"]))
          for name in ("Latin", "Middle Dutch", "German")]

left, top, width, step = 250, 122, 520, 18
slots = sum(len(found) + 1 for _, found in groups) + len(ZL3B) + 1
height = slots * step + 8
svg = g.Svg(880)
svg.text(18, 26, "Do scribes abbreviate further right inside the line?", 18, g.INK, weight="bold")
svg.text(18, 48, f"D is positive when abbreviated mid-line words sit further right. {sum(r['main']['pass'] for r in rows)} "
                 f"of {len(rows)} qualifying manuscripts pass, under half: mixed.")
svg.text(18, 66, "Grey bar: the manuscript's own shuffle null, 1st to 99th percentile.")
g.legend(svg, 852, 90, [("above null 99th percentile", g.SERIES[0]), ("below null 1st (not planned)", g.SERIES[1]),
                        ("neither", g.SERIES[-1])])
box = (left, top, width, height)
x, _ = g.axes(svg, *box, (-0.045, 0.055), (0, 0), "D, difference in mean rightwardness (0 first word, 1 last)",
              "Manuscript (date)", xfmt=lambda v: "0" if not v else f"{v:+.2f}", yfmt=lambda v: " " * 32)
svg.line(x(0), top, x(0), top + height, g.INK_SOFT, 1.2)
g.better_hint(svg, *box, "axis", label="rightward")

print("| ID | Date | D | Null q01 | Null q99 |\n|---|---|---:|---:|---:|")
y, marked = top + 4, {}
for name, found in groups:
    y += step
    svg.text(left - 8, y - 1, name, 12, g.INK, "end", "bold")
    for r in found:
        y += step
        t, label = r["main"], NAMES.get(r["id"], r["id"])
        print(f"| {r['id']} | {r['date']} | {t['d']:+.4f} | {t['q01']:+.4f} | {t['q99']:+.4f} |")
        svg.text(left - 8, y - 1, f"{label} ({r['date']})", 11, g.INK_SOFT, "end")
        svg.line(x(t["q01"]), y - 5, x(t["q99"]), y - 5, g.GRID, 7)
        for edge in (t["q01"], t["q99"]):
            svg.line(x(edge), y - 10, x(edge), y, g.INK_SOFT)
        shape, color = (("circle", g.SERIES[0]) if t["pass"] else
                        ("diamond", g.SERIES[1]) if t["d"] < t["q01"] else ("square", g.SERIES[-1]))
        verse = ", verse" if r["form"] == "verse" else ""
        g.marker(svg, shape, x(t["d"]), y - 5, color,
                 f"{r['id']} {r['date']}{verse}: D {t['d']:+.4f}, p {t['p']:.3f}, {r['abbreviated_mid']} abbreviated")
        marked[r["id"]] = (x(t["d"]), y - 5)

y += step
svg.text(left - 8, y - 1, "Voynich ZL3b, T1600", 12, g.INK, "end", "bold")
for name, d, q99 in ZL3B:
    y += step
    svg.text(left - 8, y - 1, f"{name} twins (another statistic)", 11, g.INK_SOFT, "end")
    svg.line(x(q99), y - 10, x(q99), y, g.INK_SOFT)
    g.marker(svg, "triangle", x(d), y - 5, g.SERIES[2], f"ZL3b {name}: D {d:+.4f}, null q99 {q99:+.4f}, exploratory")

g.callout(svg, *marked["H12"], "falls toward the right", dx=-30, dy=-16)
g.callout(svg, *marked["Egerton821"], "largest passing D", dx=-30, dy=-16)
bottom = g.footnote(svg, ["scripts/t1616_score.py, 1,000 shuffles, seed 1616", "T1600 ZL3b: exploratory, q99 tick only"],
                    g.host_specs(), [],
                    top + height + 44, "github.com/nmoinvaz/voynich-log")
(OUT / "d_by_manuscript.svg").write_text(svg.finish(bottom), encoding="utf-8")
