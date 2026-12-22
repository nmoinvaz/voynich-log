"""Reader recovery per seed, by plaintext and section. Usage: t536_graph.py RESULTS"""
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as D  # noqa: E402

RES = Path(sys.argv[1])
new, old, diag = (json.loads((RES / p).read_text()) for p in ("t536/t536.json", "t533/t533.json", "t536/diag.json"))
run = lambda n, L: [new["runs"][f"{n}|{L}|{s}"]["recovered"] for s in range(620, 625)]
own = lambda n, L: [diag[f"{n}|{L}|{s}"]["pliny model"] for s in range(620, 625)]
TEXTS = [("Latin (T533)", "", lambda L: [old["verdict_runs"][f"{L}|0.4|{s}"]["recovered"] for s in range(600, 605)], None),
         ("Italian", "", lambda L: run("italian", L), None),
         ("Pliny 0-1", "", lambda L: run("pliny", L), lambda L: own("pliny", L)),
         ("Pliny 20", "", lambda L: run("pliny20", L), lambda L: own("pliny20", L))]
W, H, Y0 = 360, 300, 96
REG, POST = D.SERIES[0], D.SERIES[1]
svg = D.Svg(900)
D.caption(svg, 16, 24, "The reader falls under 99% on Pliny with a Latin Bible letter model",
          "Plaintext letters recovered, one marker per seed. Higher is better. Pliny 20 is exploratory. No trait was scored.")
for x, shape, color, label in ((16, "circle", REG, "registered letter model"), (220, "diamond", POST, "held-out Pliny letter model (post hoc)")):
    D.marker(svg, shape, x + 6, 62, color, label); svg.text(x + 18, 66, label, size=11, fill=D.INK)
print("section | text | letter model | recovered per seed")
for p, L in enumerate("BA"):
    x0 = 60 + p * (W + 80)
    X, Y = D.axes(svg, x0, Y0, W, H, (-.5, 3.5), (98.5, 100), f"plaintext, section {L}", "letters recovered (%)",
                  xfmt=lambda v: "", yfmt=lambda v: f"{v:g}")
    svg.line(x0, Y(99), x0 + W, Y(99), D.INK, 1.5)
    svg.text(x0 + 4, Y(99) + 13, "control bar 99%", size=10)
    low = []
    for i, (name, _, get, post) in enumerate(TEXTS):
        for f, shape, color, dx, model in ((get, "circle", REG, -17 if post else 0, "registered"), (post, "diamond", POST, 17, "Pliny")):
            if not f: continue
            vs = f(L)
            for j, v in enumerate(vs):
                D.marker(svg, shape, X(i) + dx + (j - 2) * 6, Y(100 * v), color, f"{name}, section {L}, seed {j + 1}, {model} model: {v:.2%}")
            if model == "registered": low.append((min(vs), i))
            print(L, name, model, " ".join(f"{v:.2%}" for v in vs), sep=" | ")
        svg.text(X(i), Y0 + H + 14, name, size=11, fill=D.INK, anchor="middle")
    v, i = min(low)
    D.callout(svg, X(i) - 17, Y(100 * v), f"lowest {v:.2%}", dx=-50, dy=14)
    D.better_hint(svg, x0, Y0, W, H, "right")
height = D.footnote(svg, ["scripts/t536_other_plaintexts.py, t536_diag.py; results/t533", "seeds 620-624; Latin Bible seeds 600-604"],
                    D.host_specs(), [], Y0 + H + 70, repo_url="github.com/nmoinvaz/voynich-log")
(RES / "t536/t536.svg").write_text(svg.finish(height))
