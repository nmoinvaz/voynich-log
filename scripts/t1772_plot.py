"""Start share of every text against the share its own first-order letter chain gives, from control.json and score.json."""
import json, sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent))
from data_graphs import (INK_SOFT, SERIES, Svg, axes, better_hint, callout, footnote, host_specs,  # noqa: E402
                         legend, marker)

RES = Path(__file__).resolve().parent.parent / "results/t1772"
C, S, G = (json.loads((RES / f"{n}.json").read_text(encoding="utf-8")) for n in ("control", "score", "gate"))
texts, voy, counted, best = C["languages"], S["voynich"], set(G["counted"]), S["best_counted"]

x, y, w, h = 80, 110, 780, 500
svg = Svg(920)
svg.text(16, 24, "How many word types lose 1 or 2 first letters and are still a word?", size=15, fill="#0b0b0b")
svg.text(16, 42, "One point per text, first 30,000 tokens. The excess E2_start is the height above the lower dashed line.", size=11)
svg.text(16, 56, "Surrogate words keep each word's length and follow the text's own letter-to-letter chain.", size=11)
legend(svg, 904, 76, [("counted language", SERIES[0]), ("Coptic, Latin, Vietnamese-tok", SERIES[-1]),
                      ("planted control", SERIES[2]), ("Voynich", SERIES[1])])
xmap, ymap = axes(svg, x, y, w, h, (0, .9), (0, 1), "share expected from the letter chain (mean of 20 surrogates)",
                  "start share F, observed", xfmt=lambda v: f"{v:.1f}", yfmt=lambda v: f"{v:.1f}")
for off, end, label, at in ((0, .9, "chain level", .62), (best, 1 - best, f"largest language excess {best:+.2f}", .36)):
    svg.add(f'<line x1="{xmap(0):.1f}" y1="{ymap(off):.1f}" x2="{xmap(end):.1f}" y2="{ymap(end + off):.1f}" '
            f'stroke="{INK_SOFT}" stroke-width="1" stroke-dasharray="6 4"/>')
    svg.text(xmap(at) + 8, ymap(at + off) + 14, label, size=11)
points = [(n, t, SERIES[0] if n in counted else SERIES[-1], "circle") for n, t in texts.items()]
points += [("planted control", C["planted"], SERIES[2], "square")]
points += [(f"Voynich {n}", t, SERIES[1], "diamond") for n, t in voy.items()]
print(f"{'text':20} {'F':>6} {'chain':>6} {'excess':>7}")
for name, t, color, shape in points:
    c = t["o1"]
    marker(svg, shape, xmap(c["F_null"]), ymap(t["F"]), color,
           f"{name}: F {t['F']:.3f}, letter chain {c['F_null']:.3f}, excess {c['E_start']:+.3f}")
    print(f"{name:20} {t['F']:6.3f} {c['F_null']:6.3f} {c['E_start']:+7.3f}")
top = max(counted, key=lambda n: texts[n]["o1"]["E_start"])
for name, label, dx, dy in ((top, f"highest language: {top} {best:+.2f}", 24, -150),
                            ("Latin", f"Latin {texts['Latin']['o1']['E_start']:+.2f}", 190, 34)):
    callout(svg, xmap(texts[name]["o1"]["F_null"]), ymap(texts[name]["F"]), label, dx=dx, dy=dy)
v = voy["ZL3b"]
callout(svg, xmap(v["o1"]["F_null"]), ymap(v["F"]),
        f"Voynich {v['o1']['E_start']:+.2f} (ZL3b), {voy['IT2a']['o1']['E_start']:+.2f} (IT2a)", dx=-40, dy=80)
callout(svg, xmap(1 - best), ymap(1), "right of here, even F = 1 stays under the bar", dx=-150, dy=40)
better_hint(svg, x, y, w, h, "right", label="larger share")
height = footnote(svg, ["scripts/t1772.py and scripts/t1769.py", "XML Bible translations in dl/bible",
                        "ZL3b and IT2a paragraph text"],
                  host_specs(), [], y + h + 44, repo_url="https://github.com/nmoinvaz/voynich-log")
(RES / "t1772.svg").write_text(svg.finish(height), encoding="utf-8")
