"""G against the share of types the merge removes, from score.json and gate.json."""
import json, sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent))
from data_graphs import (INK_SOFT, SERIES, Svg, axes, better_hint, callout, footnote,  # noqa: E402
                         host_specs, legend, marker)

RES = Path(__file__).resolve().parent.parent / "results/t1776"
D = json.loads((RES / "score.json").read_text())
gate = json.loads((RES / "gate.json").read_text())["rows"][0]


def point(s):
    return 100 * (1 - s["types_after"] / s["types_before"]), s["G"]


langs = {n: point(s) for n, s in D["languages"].items() if s["G"] is not None}
voy = {k: point(D["voynich"][k]) for k in ("IT A", "IT B")}
latin = {"raw Latin": point(gate["raw"]), "planted Latin": point(gate["planted"])}

x, y, w, h = 80, 84, 790, 440
svg = Svg(920)
svg.text(16, 24, "Does merging the variant glyphs strengthen the link between neighbor words?", size=15, fill="#0b0b0b")
svg.text(16, 42, "G = link after the merge / link before, one dot per text. Above 1 the merge strengthens the link.", size=11)
legend(svg, 904, 64, [("77 languages", SERIES[0]), ("Voynich IT2a", SERIES[1]),
                      ("Latin, gate seed 1776", SERIES[2]), ("Italian (seen)", SERIES[-1])])
xmap, ymap = axes(svg, x, y, w, h, (0, 85), (0, 2.8), "types removed by the merge (%)",
                  "G (link after / link before)", xfmt=lambda v: f"{v:.0f}", yfmt=lambda v: f"{v:.1f}")
for value, label in ((1.3, "bar 1.3"), (D["p95"], f"95th percentile {D['p95']:.2f}"), (D["median"], f"median {D['median']:.2f}")):
    svg.add(f'<line x1="{x}" y1="{ymap(value):.1f}" x2="{x + w}" y2="{ymap(value):.1f}" stroke="{INK_SOFT}" '
            f'stroke-width="1" stroke-dasharray="6 4"/>')
    svg.text(x + w - 4, ymap(value) + (13 if value == D["median"] else -5), label, size=10, anchor="end")
for name, (a, g) in langs.items():
    marker(svg, "circle", xmap(a), ymap(g), SERIES[0], f"{name}: G {g:.3f}, types removed {a:.1f}%")
a, g = point(D["italian"])
marker(svg, "circle", xmap(a), ymap(g), SERIES[-1], f"Italian: G {g:.3f}, types removed {a:.1f}%")
for name, (a, g) in latin.items():
    marker(svg, "triangle", xmap(a), ymap(g), SERIES[2], f"{name}: G {g:.3f}, types removed {a:.1f}%")
for name, (a, g) in voy.items():
    marker(svg, "diamond", xmap(a), ymap(g), SERIES[1], f"Voynich {name}: G {g:.3f}, types removed {a:.1f}%")
for name, (a, g), dx, dy in (("Voynich A", voy["IT A"], 34, -8), ("Voynich B", voy["IT B"], 34, 8),
                             ("planted Latin", latin["planted Latin"], -34, -6)):
    callout(svg, xmap(a), ymap(g), f"{name} {g:.2f}", dx=dx, dy=dy)
a, g = langs["Vietnamese"]
callout(svg, xmap(a), ymap(g), f"Vietnamese {g:.2f}", dx=-30, dy=26)
better_hint(svg, x, y, w, h, where="right", label="stronger link")
for name, (a, g) in sorted({**langs, **latin, **voy}.items(), key=lambda kv: -kv[1][1]):
    print(f"{name:20} G {g:.3f} removed {a:.1f}%")
height = footnote(svg, ["scripts/t1776_score.py and t1776_gate.py, plan at 3853c4c2", "Bible corpus 44e5fca1",
                        "IT2a paragraph text"], host_specs(), [], y + h + 44,
                  repo_url="https://github.com/nmoinvaz/voynich-log")
(RES / "t1776.svg").write_text(svg.finish(height), encoding="utf-8")
