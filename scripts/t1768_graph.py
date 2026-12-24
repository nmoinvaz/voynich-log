"""rho of every text against its start share F, from score.json."""
import json, math, sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent))
from data_graphs import (INK_SOFT, SERIES, Svg, axes, callout, footnote, host_specs,  # noqa: E402
                         legend, marker)

RES = Path(__file__).resolve().parent.parent / "results/t1768"
D = json.loads((RES / "score.json").read_text())
texts, voy, counted = D["texts"], D["voynich"], set(json.loads((RES / "gate.json").read_text())["counted"])

ys = [v["rho"] for v in (*texts.values(), *voy.values())]
fs = [v["F"] for v in (*texts.values(), *voy.values())]
ylo, yhi = math.floor(min(ys) * 10) / 10, math.ceil(max(*ys, .4) * 10) / 10 + .1
xhi = math.ceil(max(fs) * 10) / 10
x, y, w, h = 80, 80, 800, 440
svg = Svg(920)
svg.text(16, 24, "Same letter pairs across the space as inside words?", size=15, fill="#0b0b0b")
svg.text(16, 42, "Spearman rho between the two pair preferences, one dot per text. Dashed line: the .40 bar.", size=11)
legend(svg, 904, 62, [("counted language", SERIES[0]), ("Coptic, Latin (not counted)", SERIES[-1]),
                      ("Voynich", SERIES[1])])
xmap, ymap = axes(svg, x, y, w, h, (0, xhi), (ylo, yhi), "start share F (types that are another type plus 1 or 2 first letters)",
                  "rho, across space vs inside words", xfmt=lambda v: f"{v:.1f}", yfmt=lambda v: f"{v:+.1f}")
svg.add(f'<line x1="{x}" y1="{ymap(.4):.1f}" x2="{x + w}" y2="{ymap(.4):.1f}" stroke="{INK_SOFT}" '
        f'stroke-width="1" stroke-dasharray="6 4"/>')
for name, t in texts.items():
    marker(svg, "circle", xmap(t["F"]), ymap(t["rho"]), SERIES[0] if name in counted else SERIES[-1],
           f"{name}: rho {t['rho']:+.3f}, F {t['F']:.3f}")
for name, t in voy.items():
    marker(svg, "diamond", xmap(t["F"]), ymap(t["rho"]), SERIES[1], f"Voynich {name}: rho {t['rho']:+.3f}, F {t['F']:.3f}")
top = max(counted, key=lambda n: texts[n]["rho"])
t = texts[top]
callout(svg, xmap(t["F"]), ymap(t["rho"]), f"highest language: {top} {t['rho']:+.2f}", dx=30, dy=-26)
for name, dx, dy in (("ZL A", -40, -20), ("ZL B", -60, 26)):
    v = voy[name]
    callout(svg, xmap(v["F"]), ymap(v["rho"]), f"Voynich {name[-1]} (ZL) {v['rho']:+.2f}", dx=dx, dy=dy)
for name, n in sorted(texts.items(), key=lambda kv: -kv[1]["rho"]):
    print(f"{name:20} rho {n['rho']:+.3f} F {n['F']:.3f}")
height = footnote(svg, ["scripts/t1768_score.py", "Bible corpus 44e5fca1", "ZL3b and IT2a paragraph text"],
                  host_specs(), [], y + h + 44, repo_url="https://github.com/nmoinvaz/voynich-log")
(RES / "t1768.svg").write_text(svg.finish(height), encoding="utf-8")
