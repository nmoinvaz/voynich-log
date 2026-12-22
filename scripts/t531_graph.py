"""Seeds missing each T448 trait, by section: T509, T524 and T531. Usage: t531_graph.py RESULTS_DIR (results/t531)"""
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402
import t448_abbreviated_latin as T448  # noqa: E402

out = Path(sys.argv[1]); R = json.load(open(out / "t531.json"))
A = json.load(open(out.parent / "t509/t509.json")); B = json.load(open(out.parent / "t524/t524.json"))
f, h = R["chosen"]["f"], R["chosen"]["h"]
MODELS = [("T509: deck s 2, fusion .06 (B only)", dg.SERIES[0], "circle",
           {"B": [x["misses"] for x in A["seeds"].values()]}),
          ("T524: deck s 2, fusion .15", dg.SERIES[1], "square",
           {L: [B["seeds"][f"{L}|{i}"]["misses"] for i in range(550, 555)] for L in "AB"}),
          (f"T531: adds quire revisions and habit, fusion {f}, h {h}", dg.SERIES[2], "diamond",
           {L: [R["verdict_runs"][f"{L}|{h}|{f}|{i}"]["misses"] for i in range(580, 585)] for L in "AB"})]
assert all(len(x) == 5 for *_, d in MODELS for x in d.values())
ROW, TOP, W = 34, 150, 300
H = ROW * len(T448.KEYS)
svg = dg.Svg(900)
total = lambda L, d: sorted(map(len, d[L]))[2]
dg.caption(svg, 16, 24, "Seeds, of 5, that miss each of the 12 traits (lower is better)",
           f"Naibbe cipher of Latin in the Voynich layout. T531 median misses: B {total('B', MODELS[2][3])}, A {total('A', MODELS[2][3])}.")
for k, (name, col, *_) in enumerate(MODELS): dg.legend(svg, 884, 64 + 16 * k, [(name, col)])
for x, L in ((215, "A"), (565, "B")):
    svg.text(x, TOP - 8, f"Section {L}" + (" (held out for T531)" if L == "A" else ""), size=11, fill=dg.INK)
    X, Y = dg.axes(svg, x, TOP, W, H, (-.25, 5.25), (len(T448.KEYS) - .5, -.5), f"seeds missing the trait, section {L}", "",
                   xfmt=lambda v: f"{v:g}", yfmt=lambda v: "")
    for n, k in enumerate(T448.KEYS):
        if n: svg.line(x, Y(n - .5), x + W, Y(n - .5), dg.GRID, 1)
        for j, (name, col, shape, d) in enumerate(MODELS):
            if L not in d: continue
            v = sum(k in m for m in d[L])
            dg.marker(svg, shape, X(v), Y(n) + (j - 1) * 9, col, f"{name}, {L}, {T448.SC.LABEL[k]}: missed on {v}/5 seeds")
    dg.better_hint(svg, x, TOP, W, H, "below", reverse=True)
for n, k in enumerate(T448.KEYS):
    svg.text(205, TOP + (n + .5) * ROW + 4, T448.SC.LABEL[k], size=11, fill=dg.INK, anchor="end")
print("trait " + " ".join(f"{m[0].split(':')[0]}-{L}" for m in MODELS for L in "AB" if L in m[3]))
for k in T448.KEYS:
    print(T448.SC.LABEL[k], *(sum(k in m for m in d[L]) for *_, d in MODELS for L in "AB" if L in d))
height = dg.footnote(svg, ["scripts/t531_combined.py, t524_one_cipher.py, t509_deck_fresh.py", "Latin Bible, first 56,000 letters",
                           "seeds: T509 480-484, T524 550-554, T531 580-584"], dg.host_specs(),
                     ["not a blind design: every part was chosen after its own runs"], TOP + H + 70, "github.com/nmoinvaz/voynich-log")
(out / "t531.svg").write_text(svg.finish(height))
