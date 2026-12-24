"""H of each text and of its 5 junction surrogates, from score.json and gate.json."""
import json, math, sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent))
from data_graphs import (INK, INK_SOFT, SERIES, Svg, axes, better_hint, callout, footnote,  # noqa: E402
                         host_specs, legend, marker)

RES = Path(__file__).resolve().parent.parent / "results/t1791"
S = json.loads((RES / "score.json").read_text())
G = json.loads((RES / "gate.json").read_text())
OLD = json.loads((RES.parent / "t1786/score.json").read_text())["languages"]

cells = [(f"{lang} B", "Currier B" if lang == "German" else "beside", c["V"], c["J"], c["outcome"])
         for lang, c in S["languages"].items()]
cells += [(f"{name} {seed}", "German control", c["V"], c["J"], c["outcome"])
          for name, d in G["controls"].items() for seed, c in d.items()]

top = math.ceil(2 * max(max(c[2]["H_restarts"]) for c in cells)) / 2 + .5
x, y, w, h = 80, 80, 740, 360
svg = Svg(880)
svg.text(16, 24, "Held-out gain H of a text and of its 5 glyph-neighbor surrogates", size=15, fill=INK)
svg.text(16, 42, "Refuted: the text beats all 5 by more than the restart spread.", size=11)
legend(svg, 864, 64, [("text: V, planted or null J0 (line: restart range)", SERIES[0]), ("its surrogates J1 to J5", SERIES[1]),
                      ("T1786 line shuffles of V", SERIES[-1])])
_, ymap = axes(svg, x, y, w, h, (0, len(cells)), (0, top), "text solved (planted and null texts are German controls)",
               "gain H (nats per adjacent pair)", xfmt=lambda v: "", yfmt=lambda v: f"{v:.1f}")
better_hint(svg, x, y, w, h, "right", label="higher gain")

step = w / len(cells)
for i, (name, role, v, js, outcome) in enumerate(cells):
    cx = x + (i + .5) * step
    svg.text(cx, y + h + 15, name, size=11, anchor="middle", fill=INK_SOFT)
    svg.text(cx, y + 14, outcome, size=10, anchor="middle", fill=INK_SOFT)
    svg.line(cx - 22, ymap(min(v["H_restarts"])), cx - 22, ymap(max(v["H_restarts"])), SERIES[0], 2)
    for k, j in enumerate(js.values()):
        marker(svg, "square", cx - 6 + 10 * k, ymap(j["H"]), SERIES[1], f"{name} J{k + 1}: {j['H']:+.3f}")
    if i < 3:
        for k in range(1, 6):
            val = OLD[name.split()[0]]["B"]["texts"][f"S{k}"]["H"]
            marker(svg, "cross", cx - 6 + 10 * (k - 1), ymap(val), SERIES[-1], f"{name} shuffle {k}: {val:+.3f}")
    marker(svg, "circle", cx - 22, ymap(v["H"]), SERIES[0], f"{name}: {v['H']:+.3f}")
split = x + 3 * step
svg.line(split, y, split, y + h, INK_SOFT, 1)

german = S["languages"]["German"]
slack = min(german["d"][k] - german["spread"][k] for k in german["d"])
callout(svg, x + .5 * step - 22, ymap(german["V"]["H"]), f"deciding: {german['outcome']}, {slack:+.2f} past spread",
        dx=10, dy=-160)

print("text            outcome    H       min_J   max_J")
for name, role, v, js, outcome in cells:
    hs = [j["H"] for j in js.values()]
    print(f"{name:15} {outcome:10} {v['H']:6.3f} {min(hs):6.3f} {max(hs):6.3f}")

height = footnote(svg, ["scripts/t1791_gate.py and t1791_score.py", "solver/ 73d38a1c", "ZL3b Currier B"], host_specs(),
                  ["surrogates also remove line and page vocabulary"], y + h + 44,
                  repo_url="https://github.com/nmoinvaz/voynich-log")
(RES / "t1791_score.svg").write_text(svg.finish(height), encoding="utf-8")
