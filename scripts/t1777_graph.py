"""Gate recovery of every planted text against its no-solve rank match and the bar, from control.json."""
import json, sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent))
from data_graphs import (INK, INK_SOFT, SERIES, Svg, axes, better_hint, callout, footnote,  # noqa: E402
                         host_specs, legend, marker)

RES = Path(__file__).resolve().parent.parent / "results/t1777"
D = json.loads((RES / "control.json").read_text())
ARM = {"words": "words (deciding)", "stems": "stems"}
groups = [(arm, lang, D["arms"][arm][lang]["seeds"]) for arm in ARM for lang in D["arms"][arm]]

x, y, w, h = 80, 80, 740, 360
svg = Svg(880)
svg.text(16, 24, "Does the solver recover a planted text?", size=15, fill="#0b0b0b")
svg.text(16, 42, "Share of known-word tokens read correctly, one mark per control seed. The bar is 40% in all 3 seeds.", size=11)
legend(svg, 864, 64, [("solver, best restart", SERIES[0]), ("rank match, no solve (not deciding)", SERIES[-1])])
_, ymap = axes(svg, x, y, w, h, (0, len(groups)), (0, 50), "planted language and arm",
               "tokens recovered (%)", xfmt=lambda v: "", yfmt=lambda v: f"{v:.0f}")
better_hint(svg, x, y, w, h, "right")
svg.add(f'<line x1="{x}" y1="{ymap(40):.1f}" x2="{x + w}" y2="{ymap(40):.1f}" stroke="{INK}" '
        f'stroke-width="1.5" stroke-dasharray="6 4"/>')
svg.text(x + 8, ymap(40) - 6, "pass bar 40%", size=11, fill=INK)

step = w / len(groups)
for i, (arm, lang, seeds) in enumerate(groups):
    cx = x + (i + .5) * step
    svg.text(cx, y + h + 15, f"{lang}, {arm}", size=11, anchor="middle", fill=INK_SOFT)
    for k, s in enumerate(seeds):
        for dx, field, color, shape in ((-24, "recovery", SERIES[0], "circle"), (16, "rank_match", SERIES[-1], "square")):
            marker(svg, shape, cx + dx + 8 * k, ymap(100 * s[field]), color,
                   f"{lang} {arm} seed {s['seed']}: {field.replace('_', ' ')} {s[field]:.1%}")

top = max(s["recovery"] for _, _, seeds in groups for s in seeds)
callout(svg, x + 1.5 * step - 16, ymap(0), f"solver: at most {top:.1%} in any seed", dx=40, dy=-150)

print("arm    language seed recovery rank_match")
for arm, lang, seeds in groups:
    for s in seeds:
        print(f"{arm:6} {lang:8} {s['seed']:4} {s['recovery']:8.3f} {s['rank_match']:10.3f}")

height = footnote(svg, ["scripts/t1777_control.py", "solver/ 73d38a1c", "Bible corpus 44e5fca1"], host_specs(),
                  ["load average above the core count while solving: timing only, values repeat byte for byte"],
                  y + h + 44, repo_url="https://github.com/nmoinvaz/voynich-log")
(RES / "t1777_gate.svg").write_text(svg.finish(height), encoding="utf-8")
