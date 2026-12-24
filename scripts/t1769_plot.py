"""Start share of every text against the share its random-string surrogates give, from control.json and score.json."""
import json, sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent))
from data_graphs import (INK_SOFT, SERIES, Svg, axes, callout, footnote, host_specs,  # noqa: E402
                         legend, marker)

RES = Path(__file__).resolve().parent.parent / "results/t1769"
C, S, G = (json.loads((RES / f"{n}.json").read_text()) for n in ("control", "score", "gate"))
texts, voy, counted, best = C["languages"], S["voynich"], set(G["counted"]), S["best_counted"]

x, y, w, h = 80, 84, 800, 460
svg = Svg(920)
svg.text(16, 24, "How many word types lose 1 or 2 first letters and are still a word?", size=15, fill="#0b0b0b")
svg.text(16, 42, "One point per text, first 30,000 tokens. The excess E_start is the height above the lower dashed line.", size=11)
svg.text(16, 56, "Random strings keep word lengths and letter frequencies, not letter order.", size=11)
legend(svg, 904, 74, [("counted language", SERIES[0]), ("Coptic, Latin, Vietnamese-tok", SERIES[-1]),
                      ("planted control", SERIES[2]), ("Voynich", SERIES[1])])
xmap, ymap = axes(svg, x, y, w, h, (0, .25), (0, 1), "share expected from random strings (mean of 20)",
                  "start share F, observed", xfmt=lambda v: f"{v:.2f}", yfmt=lambda v: f"{v:.1f}")
for off, label in ((0, "chance"), (best, f"largest language excess {best:+.2f}")):
    svg.add(f'<line x1="{xmap(0):.1f}" y1="{ymap(off):.1f}" x2="{xmap(.25):.1f}" y2="{ymap(off + .25):.1f}" '
            f'stroke="{INK_SOFT}" stroke-width="1" stroke-dasharray="6 4"/>')
    svg.text(xmap(.25) - 4, ymap(off + .25) - 6, label, size=11, anchor="end")
points = [(n, t, SERIES[0] if n in counted else SERIES[-1], "circle") for n, t in texts.items()]
points += [("planted control", C["planted"], SERIES[2], "square")]
points += [(f"Voynich {n}", t, SERIES[1], "diamond") for n, t in voy.items()]
for name, t, color, shape in points:
    marker(svg, shape, xmap(t["F_null"]), ymap(t["F"]), color,
           f"{name}: F {t['F']:.3f}, random strings {t['F_null']:.3f}, excess {t['E_start']:+.3f}")
    print(f"{name:20} F {t['F']:.3f} chance {t['F_null']:.3f} E {t['E_start']:+.3f}")
top = max(counted, key=lambda n: texts[n]["E_start"])
for name, label, dx, dy in ((top, f"highest language: {top} {texts[top]['E_start']:+.2f}", 124, -70),
                            ("Latin", f"Latin {texts['Latin']['E_start']:+.2f}", 200, 28),
                            ("Coptic-NT", f"Coptic {texts['Coptic-NT']['E_start']:+.2f}", 60, -12)):
    callout(svg, xmap(texts[name]["F_null"]), ymap(texts[name]["F"]), label, dx=dx, dy=dy)
v = voy["ZL3b"]
callout(svg, xmap(v["F_null"]), ymap(v["F"]),
        f"Voynich {v['E_start']:+.2f} (ZL3b), {voy['IT2a']['E_start']:+.2f} (IT2a)", dx=40, dy=30)
height = footnote(svg, ["scripts/t1769.py", "XML Bible translations in dl/bible", "ZL3b and IT2a paragraph text"],
                  host_specs(), [], y + h + 44, repo_url="https://github.com/nmoinvaz/voynich-log")
(RES / "t1769.svg").write_text(svg.finish(height), encoding="utf-8")
