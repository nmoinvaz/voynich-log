"""Graph of T511's measures, A (fitted) beside B (q refitted only). Usage: t511_graph.py RESULTS_DIR (results/t511)"""
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402

out = Path(sys.argv[1]); R = json.load(open(out / "t511.json"))
V, S, fit = R["voynich"], R["seeds"], R["fit"]
BLUE = dg.SERIES[0]
pct = lambda v: f"{v:.0%}"
PANELS = [("single", "Singleton types (band: within 10%)", "singleton types (share)", (.5, .8), lambda t: (t * .9, t * 1.1), pct, "{:.1%}"),
          ("split", "Split share (band: within 25%)", "one-off types that split (share)", (0, .6), lambda t: (t * .75, t * 1.25), pct, "{:.1%}"),
          ("h2c", "h2, characters (band: within .15 bit)", "h2 (bits per character)", (1.7, 2.4), lambda t: (t - .15, t + .15), lambda v: f"{v:.1f}", "{:.3f}"),
          ("misses", "T448 traits missed (band: at most 4)", "traits missed (of 12)", (0, 8), lambda t: (0, 4), lambda v: f"{v:g}", "{}")]
svg = dg.Svg(900)
dg.caption(svg, 60, 24, f"One deck fitted on A (s {fit['s']}, f {fit['f']}), only q refitted on B ({fit['q']['B']:.2f}): {R['verdict']}",
           "Points: seeds 490 to 494. Line: Voynich. Shaded: the pass band. The verdict counts B only.")
dg.legend(svg, 880, 62, [("cipher, one seed", BLUE), ("Voynich", dg.INK_SOFT)])
for i, (k, title, ylab, lim, band, yfmt, tip) in enumerate(PANELS):
    x, y, w, h = 70 + i % 2 * 440, 105 + i // 2 * 300, 340, 210
    svg.text(x, y - 14, title, size=11, fill=dg.INK)
    X, Y = dg.axes(svg, x, y, w, h, (0, 2), lim, "Currier language", ylab, xfmt=lambda v: {.5: "A", 1.5: "B"}.get(v, ""), yfmt=yfmt)
    for c, L in enumerate("AB"):
        left, right = X(c + .2), X(c + .8)
        target = V[L].get(k, 0)
        lo, hi = band(target)
        top, bottom = Y(min(hi, lim[1])), Y(max(lo, lim[0]))
        svg.add(f'<rect x="{left:.1f}" y="{top:.1f}" width="{right - left:.1f}" height="{bottom - top:.1f}" fill="{BLUE}" fill-opacity="0.10"/>')
        if k != "misses": svg.line(left, Y(target), right, Y(target), dg.INK_SOFT, 1.5)
        for n, seed in enumerate(range(490, 495)):
            r = S[f"{L}|{seed}"]; v = len(r[k]) if k == "misses" else r[k]
            dg.marker(svg, "circle", X(c + .3 + .1 * n), Y(v), BLUE, f"{L} seed {seed}: {tip.format(v)}")
    if k == "split":
        v = R["median"]["B"][k]
        dg.callout(svg, X(1.5), Y(v), f"B {v:.1%}, floor {V['B'][k] * .75:.1%}", dx=-60, dy=-48)
    if k == "single":
        v = R["median"]["B"][k]
        dg.callout(svg, X(1.5), Y(v), f"B {v:.1%}, Voynich {V['B'][k]:.1%}", dx=-60, dy=48)
print("layout seed single split h2c misses")
for key, r in S.items(): print(key, f"{r['single']:.1%} {r['split']:.1%} {r['h2c']:.3f} {len(r['misses'])}")
height = dg.footnote(svg, ["scripts/t511_one_scribe.py", "Greshko Naibbe tables", "Latin Bible, first 56,000 letters"], dg.host_specs(),
                     ["not a blind design: T504's scores were already seen"], 650, "github.com/nmoinvaz/voynich-log")
(out / "t511.svg").write_text(svg.finish(height))
