"""Gate recovery of every planted text, each restart, the rank key and the ceiling, from gate.json and diag.json."""
import json, sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent))
from data_graphs import (INK, INK_SOFT, SERIES, Svg, axes, better_hint, callout, footnote,  # noqa: E402
                         host_specs, legend, marker)

RES = Path(__file__).resolve().parent.parent / "results/t1784"
G = json.loads((RES / "gate.json").read_text())
CEIL = {(r["language"], r["seed"]): r["ceiling"] for r in json.loads((RES / "diag.json").read_text())["rows"]}
texts = [(lang, s) for lang, d in G["languages"].items() for s in d["seeds"]]

x, y, w, h = 80, 80, 740, 360
svg = Svg(880)
svg.text(16, 24, "Can the solver recover a planted text?", size=15, fill="#0b0b0b")
svg.text(16, 42, "Share of scorable tokens read correctly. The bar is 40% in all 3 seeds of a language.", size=11)
legend(svg, 864, 64, [("best-objective restart (judged)", SERIES[0]), ("other restarts", SERIES[2]),
                      ("rank key, no solve", SERIES[-1]), ("best any key could do", SERIES[1])])
_, ymap = axes(svg, x, y, w, h, (0, len(texts)), (0, 100), "planted language and seed",
               "tokens recovered (%)", xfmt=lambda v: "", yfmt=lambda v: f"{v:.0f}")
better_hint(svg, x, y, w, h, "right")
svg.line(x, ymap(40), x + w, ymap(40), INK, 1.5)
svg.text(x + 8, ymap(44), "pass bar 40%", size=11, fill=INK)

step = w / len(texts)
for i, (lang, s) in enumerate(texts):
    cx = x + (i + .5) * step
    svg.text(cx, y + h + 15, f"{lang} {s['seed']}", size=11, anchor="middle", fill=INK_SOFT)
    others = list(s["recovery_by_restart"])
    others.remove(s["recovery"])
    for k, v in enumerate(others):
        marker(svg, "triangle", cx - 14 + 3 * k, ymap(100 * v), SERIES[2], f"{lang} seed {s['seed']}: restart {v:.1%}")
    for shape, v, color, name in (("circle", s["recovery"], SERIES[0], "best objective"),
                                  ("square", s["rank_recovery"], SERIES[-1], "rank key"),
                                  ("diamond", CEIL[lang, s["seed"]], SERIES[1], "ceiling")):
        marker(svg, shape, cx + 14 if shape == "circle" else cx, ymap(100 * v), color,
               f"{lang} seed {s['seed']}: {name} {v:.1%}")

low = min(CEIL.values())
callout(svg, x + .5 * step, ymap(100 * low), f"at least {low:.0%} was reachable", dx=40, dy=50)

print("language seed judged rank_key ceiling min_restart max_restart")
for lang, s in texts:
    r = s["recovery_by_restart"]
    print(f"{lang:8} {s['seed']:4} {s['recovery']:6.3f} {s['rank_recovery']:8.3f} {CEIL[lang, s['seed']]:7.3f} "
          f"{min(r):11.3f} {max(r):11.3f}")

height = footnote(svg, ["scripts/t1784_gate.py", "solver/ 73d38a1c", "Bible corpus as in gate.json"], host_specs(),
                  ["load average above the core count while solving: timing only, values repeat byte for byte"],
                  y + h + 44, repo_url="https://github.com/nmoinvaz/voynich-log")
(RES / "t1784_gate.svg").write_text(svg.finish(height), encoding="utf-8")
