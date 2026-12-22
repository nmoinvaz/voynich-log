"""Graph of T509's B measures per seed. Usage: t509_graph.py RESULTS_DIR (results/t509)"""
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402

out = Path(sys.argv[1]); R = json.load(open(out / "t509.json"))
V, S = R["voynich"], R["seeds"]
seeds = [int(s) for s in S]
BLUE = dg.SERIES[0]
pct = lambda v: f"{v:.0%}"
PANELS = [("single", "Singleton types (pass: within 10%)", "singleton types (share)", (.5, .8), (V["single"] * .9, V["single"] * 1.1), pct, "{:.1%}"),
          ("split", "Split share (pass: within 25%)", "one-off types that split (share)", (0, .6), (V["split"] * .75, V["split"] * 1.25), pct, "{:.1%}"),
          ("misses", "T448 traits missed (pass: at most 4)", "traits missed (of 12)", (0, 8), (0, 4), lambda v: f"{v:g}", "{}"),
          ("h2c", "h2, characters (reported, not counted)", "h2 (bits per character)", (1.7, 2.3), None, lambda v: f"{v:.1f}", "{:.3f}")]
svg = dg.Svg(900)
dg.caption(svg, 60, 24, f"T497's B setting on fresh seeds, read by T504's reader: {R['verdict']}",
           "Points: seeds 480 to 484. Line: Voynich B. Shaded: the pass band.")
dg.legend(svg, 880, 62, [("cipher, one seed", BLUE), ("Voynich B", dg.INK_SOFT)])
for i, (k, title, ylab, lim, band, yfmt, tip) in enumerate(PANELS):
    x, y, w, h = 70 + i % 2 * 440, 105 + i // 2 * 300, 340, 210
    svg.text(x, y - 14, title, size=11, fill=dg.INK)
    X, Y = dg.axes(svg, x, y, w, h, (479.5, 484.5), lim, "seed", ylab, xfmt=lambda v: f"{v:g}" if v == int(v) else "", yfmt=yfmt)
    if band:
        top, bottom = Y(min(band[1], lim[1])), Y(max(band[0], lim[0]))
        svg.add(f'<rect x="{x}" y="{top:.1f}" width="{w}" height="{bottom - top:.1f}" fill="{BLUE}" fill-opacity="0.10"/>')
    vy = V.get(k)
    if vy is not None: svg.line(x, Y(vy), x + w, Y(vy), dg.INK_SOFT, 1.5)
    for s in seeds:
        v = len(S[str(s)][k]) if k == "misses" else S[str(s)][k]
        dg.marker(svg, "circle", X(s), Y(v), BLUE, f"seed {s}: {tip.format(v)}")
    if k == "single":
        low = min(seeds, key=lambda s: S[str(s)][k])
        dg.callout(svg, X(low), Y(S[str(low)][k]), f"closest to the band edge: {S[str(low)][k]:.1%}, floor {band[0]:.1%}", dx=30, dy=28)
    if k == "split":
        svg.line(x, Y(V[k] / 2), x + w, Y(V[k] / 2), dg.WARN, 1)
        svg.text(x + w - 4, Y(V[k] / 2) + 13, "refuted below this", size=10, anchor="end")
print("seed single split misses h2c")
for s in seeds:
    r = S[str(s)]; print(s, f"{r['single']:.1%} {r['split']:.1%} {len(r['misses'])} {r['h2c']:.3f}")
height = dg.footnote(svg, ["scripts/t509_deck_fresh.py", "Greshko Naibbe tables", "Latin Bible, first 56,000 letters"], dg.host_specs(),
                     ["not a blind design: fixed after T497's and T504's scores were seen"], 650, "github.com/nmoinvaz/voynich-log")
(out / "t509.svg").write_text(svg.finish(height))
