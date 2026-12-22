"""T596 graph: D +/- SE of the planted controls, and why the control falls short. Usage: t596_plot.py OUTDIR"""
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent))
import data_graphs as G  # noqa: E402

out = Path(sys.argv[1])
c = json.loads((out / "controls.json").read_text())["texts"]
e = json.loads((out / "explain.json").read_text())
svg = G.Svg(860)
X, W = 230, 520


def rows(y, names):
    for i, n in enumerate(names):
        svg.text(X - 12, y + 20 + 30 * i + 4, n, size=12, fill=G.INK, anchor="end")


G.caption(svg, 16, 26, "Coupling at the cut minus coupling across spaces, Voynich B", "D = S - E, bars are D ± SE. "
          "A dropped space should bring D to 0. Voynich A, T581 and T590 were not measured (control failed).")
y, names = 62, ["unplanted", "2% joined", "5% joined", "2% planted only", "5% planted only"]
keys = ["unplanted", "2%", "5%", "2% planted only", "5% planted only"]
x, ym = G.axes(svg, X, y, W, 160, (-.2, .05), (5, 0), "D (bits of MI excess)", "Voynich B text", lambda v: f"{v + 0:+.2f}" if abs(v) > 1e-9 else "0",
               lambda v: " " * 26)
rows(y - 5, names)
svg.line(x(0), y, x(0), y + 160, G.INK_SOFT, 1.5)
for i, k in enumerate(keys):
    r, py = c[k], y + 15 + 30 * i
    col = G.SERIES[1] if "only" in k else G.SERIES[0]
    svg.line(x(r["D"] - r["SE"]), py, x(r["D"] + r["SE"]), py, col, 2)
    G.marker(svg, "circle", x(r["D"]), py, col, f"{k}: D {r['D']:+.3f}, SE {r['SE']:.3f}, n {r['n']}")
    svg.text(x(r["D"] + r["SE"]) + 6, py + 4, f"{r['D']:+.3f}", size=11, tabular=True)
G.callout(svg, x(c["5%"]["D"]), y + 75, "moved 1.7 SE, needed 2", -120, 0)
G.better_hint(svg, X, y, W, 160, "axis", label="space-like")

y = 300
G.caption(svg, 16, y, "Excess of the planted joins' own cut pairs (exploratory)", "All joins behave like spaces. "
          "Keeping only the joined words that occur once removes the repeated pairs, which carry the coupling.")
y += 36
x, ym = G.axes(svg, X, y, W, 180, (0, .7), (6, 0), "MI excess at the cut (bits)", "planted pairs", lambda v: f"{v:.1f}",
               lambda v: " " * 26)
i = 0
for d in ("2%", "5%"):
    for k, v in e[d].items():
        py = y + 15 + 30 * i
        svg.text(X - 12, py + 4, f"{d}: {k}", size=12, fill=G.INK, anchor="end")
        col = G.SERIES[1] if k == "joins that are one-offs" else G.SERIES[0]
        G.marker(svg, "circle", x(v["excess"]), py, col, f"{d} {k}: {v['excess']:.3f}, {v['n']} pairs")
        svg.text(x(v["excess"]) + 9, py + 4, f"{v['excess']:.3f} ({v['n']})", size=11, tabular=True)
        i += 1
G.callout(svg, x(e["5%"]["joins that are one-offs"]["excess"]), y + 135, "true dropped spaces, yet below E", 110, 24)
E = e["5%"]["all joins"]["E"]
svg.line(x(E), y, x(E), y + 180, G.SERIES[2], 1.5)
svg.text(x(E) + 4, y + 176, f"E {E:.3f}", size=11, fill=G.INK)

h = G.footnote(svg, ["scripts/t596_cut_coupling.py, ZL3b"], G.host_specs(), [], y + 180 + 40,
               "https://github.com/nmoinvaz/voynich-log")
(out / "t596.svg").write_text(svg.finish(h))
for k in keys: print(k, f"{c[k]['D']:+.3f} {c[k]['SE']:.3f}")
