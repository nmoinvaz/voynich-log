"""T448 misses per seed, by plaintext and section, beside T533's Latin Bible. Usage: t543_graph.py RESULTS"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as D  # noqa: E402

RES = Path(sys.argv[1])
new, old = (json.loads((RES / p).read_text()) for p in ("t543/t543.json", "t533/t533.json"))
TEXTS = [("Italian", "italian", D.SERIES[0], "circle"), ("Pliny 20 on", "pliny20", D.SERIES[1], "diamond"),
         ("Latin (T533)", None, D.SERIES[-1], "square")]
runs = lambda n, L: ([new["runs"][f"{n}|{L}|{s}"] for s in range(650, 655)] if n
                     else [old["verdict_runs"][f"{L}|0.4|{s}"] for s in range(600, 605)])
W, H, Y0 = 360, 300, 96
top = max(6, 1 + max(len(x["misses"]) for _, n, *_ in TEXTS for L in "BA" for x in runs(n, L)))
svg = D.Svg(900)
D.caption(svg, 16, 24, "Traits missed by T533's scribe on three plaintexts",
          "T448 traits missed of 12, one marker per seed; the short line is the median. Lower is better. Latin Bible from T533.")
print("section | text | misses per seed | median")
for p, L in enumerate("BA"):
    x0 = 60 + p * (W + 80)
    X, Y = D.axes(svg, x0, Y0, W, H, (-.5, 2.5), (0, top), f"plaintext, section {L}", "traits missed (of 12)",
                  xfmt=lambda v: "", yfmt=lambda v: f"{v:g}")
    bars = [(2 if L == "B" else 3, f"favored: median at or under {2 if L == 'B' else 3}")]
    if L == "B": bars.append((5, "refuted: median 5 or more"))
    for v, label in bars:
        svg.line(x0, Y(v), x0 + W, Y(v), D.INK, 1.5); svg.text(x0 + W - 4, Y(v) - 7, label, size=10, anchor="end")
    for i, (name, n, color, shape) in enumerate(TEXTS):
        vs = [len(x["misses"]) for x in runs(n, L)]
        m = statistics.median(vs)
        svg.line(X(i) - 26, Y(m), X(i) + 26, Y(m), color, 3)
        for j, v in enumerate(vs):
            D.marker(svg, shape, X(i) + (j - 2) * 11, Y(v), color, f"{name}, section {L}, seed {j + 1}: {v} missed")
        svg.text(X(i), Y0 + H + 14, name, size=11, fill=D.INK, anchor="middle")
        print(L, name, " ".join(map(str, vs)), f"{m:g}", sep=" | ")
    D.better_hint(svg, x0, Y0, W, H, "right", reverse=True)
height = D.footnote(svg, ["scripts/t543_own_model.py (seeds 650-654), t533_edge_card.py (seeds 600-604)",
                          "reader letter model: each plaintext's own work, apart from the enciphered letters"],
                    D.host_specs(), [], Y0 + H + 70, repo_url="github.com/nmoinvaz/voynich-log")
(RES / "t543/t543.svg").write_text(svg.finish(height))
