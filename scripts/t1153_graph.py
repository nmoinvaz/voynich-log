"""Word-initial share of the S2 mark class per text, T516's value and the replay's, with the 2% line.
Writes results/t1153/word_initial.svg. Usage: t1153_graph.py (from the repo root)"""
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import data_graphs as G  # noqa: E402

D = Path("results/t1153")
old, new = (json.loads((Path(d) / "t516.json").read_text()) for d in ("results/t516", D / "replay"))
TEXTS = [("control", "Latin/free"), ("control", "Italian/free"), ("control", "Latin/fixed"), ("control", "Italian/fixed"),
         ("voynich", "A"), ("voynich", "B"), ("extra", "IT2a A"), ("extra", "IT2a B"), ("negative", "Latin"), ("negative", "Italian")]
NAMES = ["Latin marks, free", "Italian marks, free", "Latin marks, fixed", "Italian marks, fixed", "Voynich A (ZL3b)",
         "Voynich B (ZL3b)", "Voynich A (IT2a)", "Voynich B (IT2a)", "Latin plain letters", "Italian plain letters"]
W, X, PW, TOP, ROW = 760, 172, 496, 92, 26
PH = ROW * len(TEXTS)
line = 200 * old["c"]

svg = G.Svg(W)
svg.text(16, 24, "T1153: the replay of T516 lands on the old values", size=15, fill=G.INK, weight="bold")
svg.text(16, 42, "Share of mark-class tokens that start a word, S2 split. An abugida's marks may do so in at most 2%.", size=11)
G.legend(svg, W - 16, 62, [("T516", G.SERIES[0]), ("replay", G.SERIES[1])])
xm, ym = G.axes(svg, X, TOP, PW, PH, (0, 12), (0, len(TEXTS)), "word-initial share of mark tokens (%)", "text (one row each)",
                xfmt=lambda v: f"{v:g}", yfmt=lambda v: " " * 22)  # blank ticks push the y title clear of the row names
svg.line(xm(line), TOP, xm(line), TOP + PH, G.INK_SOFT)
svg.text(xm(line) + 4, TOP + 12, f"{line:g}% line", size=11)
for i, ((group, key), name) in enumerate(zip(TEXTS, NAMES)):
    a, b = (100 * r[group][key]["S2"]["initial"] for r in (old, new))
    y = TOP + ROW * (i + .5)
    svg.text(X - 8, y + 4, name, size=11, anchor="end")
    G.marker(svg, "circle", xm(a), y - 4, G.SERIES[0], f"{name}, T516: {a:.4f}%")
    G.marker(svg, "diamond", xm(b), y + 4, G.SERIES[1], f"{name}, replay: {b:.4f}%")
    svg.text(xm(max(a, b)) + 12, y + 4, f"{b:.2f}%", size=11, tabular=True)
    print(f"{name}\t{a:.4f}\t{b:.4f}")
G.better_hint(svg, X, TOP, PW, PH, "axis", label="mark-like", reverse=True)
G.callout(svg, xm(100 * new["voynich"]["B"]["S2"]["initial"]), ym(len(TEXTS) - 5.5), "Voynich B is over twice the line", dx=70, dy=-22)
h = G.footnote(svg, ["scripts/t516_abugida_groups.py, unchanged, python 3.14.10", "T516: results/t516/t516.json (x86 Linux sprite)",
                     "replay: results/t1153/replay/t516.json"], G.host_specs(), [], TOP + PH + 48,
               "https://github.com/nmoinvaz/voynich-log")
(D / "word_initial.svg").write_text(svg.finish(h))
