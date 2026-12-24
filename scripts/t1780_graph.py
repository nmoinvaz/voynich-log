"""G against the share of types each merge removes, IT2a, from score.json."""
import json, sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent))
from data_graphs import (INK_SOFT, SERIES, Svg, axes, better_hint, callout, dodge_markers,  # noqa: E402
                         footnote, host_specs, legend, marker)

RES = Path(__file__).resolve().parent.parent / "results/t1780"
D = json.loads((RES / "score.json").read_text())
LABELS = ("edge and twin merge (T1776)", "thinned interior merge, 5 seeds", "drop the first glyph",
          "3 interior classes")


def point(s):
    return 100 * s["share"], s["G"]


svg = Svg(920)
svg.text(16, 24, "Does an interior merge of the same size raise the word link as much as the edge merge?", size=15,
         fill="#0b0b0b")
svg.text(16, 42, "G = link after the merge / link before. Squares are the unthinned pair, which does not decide.",
         size=11)
legend(svg, 904, 64, list(zip(LABELS, SERIES)))
w, h, y = 360, 400, 110
for x, section in ((76, "IT A"), (500, "IT B")):
    svg.text(x, y - 14, f"IT2a, Currier {section[-1]}", size=12, fill="#0b0b0b")
    xmap, ymap = axes(svg, x, y, w, h, (30, 70), (1.0, 2.1), "types removed by the merge (%)",
                      "G (link after / link before)", xfmt=lambda v: f"{v:.0f}", yfmt=lambda v: f"{v:.1f}")
    edge = point(D["edge"][section])
    for value, label in ((1.3, "supported: below 1.3"), (edge[1] - .3, f"and at or below {edge[1] - .3:.2f}"),
                         (edge[1] - .1, f"refuted: at or above {edge[1] - .1:.2f}")):
        svg.add(f'<line x1="{x}" y1="{ymap(value):.1f}" x2="{x + w}" y2="{ymap(value):.1f}" stroke="{INK_SOFT}" '
                f'stroke-width="1" stroke-dasharray="6 4"/>')
        svg.text(x + w - 4, ymap(value) - 4, label, size=10, anchor="end")
    thinned = [point(v) for v in D["inner"][section].values()]
    spread = dodge_markers({i: {0: (xmap(a), ymap(g))} for i, (a, g) in enumerate(thinned)}, step=7, tol=12)
    for i, (a, g) in enumerate(thinned):
        marker(svg, "circle", *spread[i][0], SERIES[1], f"thinned interior: G {g:.3f}, types removed {a:.1f}%")
    marker(svg, "circle", xmap(edge[0]), ymap(edge[1]), SERIES[0],
           f"edge and twin: G {edge[1]:.3f}, types removed {edge[0]:.1f}%")
    for color, name in ((SERIES[2], "first"), (SERIES[3], "classes")):
        a, g = point(D["pair"][section][name])
        marker(svg, "square", xmap(a), ymap(g), color, f"{name}: G {g:.3f}, types removed {a:.1f}%")
    low, high = min(g for _, g in thinned), max(g for _, g in thinned)
    mid = sum(g for _, g in thinned) / len(thinned)
    callout(svg, xmap(thinned[0][0]), ymap(mid), f"{low:.2f} to {high:.2f}", dx=-44, dy=34)
    callout(svg, xmap(edge[0]), ymap(edge[1]), f"edge {edge[1]:.2f}", dx=-40, dy=-18)
    for label, (a, g) in zip(LABELS, [edge, (thinned[0][0], mid), point(D["pair"][section]["first"]),
                                      point(D["pair"][section]["classes"])]):
        print(f"{section} {label:34} G {g:.3f} removed {a:.1f}%")
better_hint(svg, 500, y, w, h, where="right", label="stronger link")
height = footnote(svg, ["scripts/t1780_score.py, plan at 80b391fc", "IT2a paragraph text"], host_specs(), [],
                  y + h + 44, repo_url="https://github.com/nmoinvaz/voynich-log")
(RES / "t1780.svg").write_text(svg.finish(height), encoding="utf-8")
