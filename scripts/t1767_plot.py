"""T1767 graph: start share F against junction J per language. Usage: t1767_plot.py RESULTSDIR"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from data_graphs import (INK, SERIES, Svg, axes, better_hint, callout, caption, footnote, host_specs, legend,  # noqa: E402
                         marker, nice_ticks)

out = Path(sys.argv[1]); d = json.loads((out / "score.json").read_text(encoding="utf-8"))
lang, voy, t, counted = d["languages"], d["voynich"], d["tests"]["main"], set(d["counted"])
pts = [("counted", "circle", SERIES[0], s, v) for s, v in lang.items() if s in counted]
pts += [("seen, not counted", "square", SERIES[1], s, lang[s]) for s in ("Coptic-NT", "Latin")]
pts += [("Voynich", "diamond", SERIES[2], k, voy[k]) for k in ("ZL3b", "IT2a")]
W, H, X, Y, PW, PH = 900, 520, 70, 76, 780, 500
xs, ys = [p[4]["F"] for p in pts], [p[4]["J"] for p in pts]
xr, yr = (0, max(xs) * 1.08), (min(0, min(ys)) - .01, max(ys) * 1.1)
svg = Svg(W)
caption(svg, 16, 24, f"Start share F and word junction J: Spearman rho {t['rho']:+.3f}, one-sided p {t['p']:.4f}, "
        f"{t['n']} languages ({d['verdict']})", "one point per Bible translation or Voynich transcription; hover for its name")
legend(svg, X + PW, 62, [("counted", SERIES[0]), ("seen, not counted (square)", SERIES[1]), ("Voynich (diamond)", SERIES[2])])
xm, ym = axes(svg, X, Y, PW, PH, xr, yr, "start share F (share of repeated types that stay a type without 1-2 first letters)",
              "junction J (bits above shuffle)", xfmt=lambda v: f"{v:.2f}", yfmt=lambda v: f"{v:.2f}")
for _, shape, color, name, v in pts:
    marker(svg, shape, xm(v["F"]), ym(v["J"]), color, f"{name}: F {v['F']:.4f}, J {v['J']:+.4f}")
for name, v, dx, dy in (("Voynich ZL3b", voy["ZL3b"], -40, -30), ("Coptic-NT", lang["Coptic-NT"], 40, 26),
                        ("Latin", lang["Latin"], 40, 30)):
    callout(svg, xm(v["F"]), ym(v["J"]), name, dx=dx, dy=dy)
better_hint(svg, X, Y, PW, PH, "inside", label="stronger junction")
height = footnote(svg, ["scripts/t1767.py", "texts: dl/bible 44e5fca, IVTFF ZL3b and IT2a"], host_specs(), [],
                  Y + PH + 44, "https://github.com/nmoinvaz/voynich-log")
(out / "t1767.svg").write_text(svg.finish(height), encoding="utf-8")
print("| Point | Kind | F | J |\n|---|---|---:|---:|")
for kind, _, _, name, v in sorted(pts, key=lambda p: -p[4]["J"]):
    print(f"| {name} | {kind} | {v['F']:.4f} | {v['J']:+.4f} |")
