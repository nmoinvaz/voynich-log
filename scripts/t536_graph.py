"""Traits missed per seed, by plaintext and section. Usage: t536_graph.py RESULTS"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as D  # noqa: E402

RES = Path(sys.argv[1])
new, old = json.loads((RES / "t536/t536.json").read_text()), json.loads((RES / "t533/t533.json").read_text())
TEXTS = [("Latin Bible", "T533", D.SERIES[-1], lambda L: [old["verdict_runs"][f"{L}|0.4|{s}"] for s in range(600, 605)])] + [
    (name, sub, color, lambda L, n=n: [new["runs"][f"{n}|{L}|{s}"] for s in range(620, 625)])
    for n, name, sub, color in (("italian", "Italian Bible", "", D.SERIES[0]), ("pliny", "Pliny", "books 0-1", D.SERIES[1]),
                                ("pliny20", "Pliny 20", "exploratory", D.SERIES[2]))]
BARS = {"B": ((2, "favored ≤ 2"), (5, "refuted ≥ 5")), "A": ((3, "favored ≤ 3"),)}
W, H, Y0 = 360, 300, 76
top = max(len(x["misses"]) for *_, get in TEXTS for L in "BA" for x in get(L))
top = max(6, top + 1)
svg = D.Svg(900)
D.caption(svg, 16, 24, "T533's scribe on other plaintexts: T448 traits missed, of 12",
          "One marker per seed, bar = median of five. Lower is better. Grid lines name the registered bars.")
print("section | text | misses per seed | median")
for p, L in enumerate("BA"):
    x0 = 60 + p * (W + 80)
    X, Y = D.axes(svg, x0, Y0, W, H, (-.5, 3.5), (0, top), f"plaintext, section {L}", "traits missed (of 12)",
                  xfmt=lambda v: "", yfmt=lambda v: f"{v:g}")
    for v, label in BARS[L]:
        svg.line(x0, Y(v), x0 + W, Y(v), D.INK_SOFT)
        svg.text(x0 + 4, Y(v) - 4, label, size=10)
    medians = []
    for i, (name, sub, color, get) in enumerate(TEXTS):
        n = [len(x["misses"]) for x in get(L)]
        md = statistics.median(n); medians.append(md)
        svg.line(X(i) - 30, Y(md), X(i) + 30, Y(md), color, 3)
        for j, (v, x) in enumerate(zip(n, get(L))):
            D.marker(svg, "circle", X(i) + (j - 2) * 12, Y(v), color,
                     f"{name}, section {L}, seed {j + 1}: {v} missed ({', '.join(x['misses']) or 'none'})")
        svg.text(X(i), Y0 + H + 14, name, size=11, fill=D.INK, anchor="middle")
        if sub: svg.text(X(i), Y0 + H + 27, sub, size=10, anchor="middle")
        print(L, name, n, md, sep=" | ")
    i = max(range(4), key=lambda i: (medians[i], i))
    D.callout(svg, X(i), Y(medians[i]), f"highest median {medians[i]:g}", dx=-30, dy=-70)
    D.better_hint(svg, x0, Y0, W, H, "inside", reverse=True)
height = D.footnote(svg, ["scripts/t536_other_plaintexts.py; results/t533", "seeds 620-624; Latin Bible seeds 600-604"],
                    D.host_specs(), [], Y0 + H + 70, repo_url="github.com/nmoinvaz/voynich-log")
(RES / "t536/t536.svg").write_text(svg.finish(height))
