"""H of each gate text's edge-only and position-only surrogates, from gate.json."""
import json, sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent))
from data_graphs import (INK, INK_SOFT, SERIES, Svg, axes, better_hint, callout, footnote,  # noqa: E402
                         host_specs, legend, marker)

RES = Path(__file__).resolve().parent.parent / "results/t1793"
G = json.loads((RES / "gate.json").read_text())["controls"]

lo, hi = .50, .90
x, y, w, h = 80, 112, 740, 340
svg = Svg(880)
svg.text(16, 24, "T1793 gate: edge-only against position-only surrogates of texts with no message", size=15, fill=INK)
svg.text(16, 42, "D = mean edge-only H minus mean position-only H. Junction texts need D above +.05, position texts below -.05.",
         size=11)
legend(svg, 864, 64, [("edge-only JE1 to JE5", SERIES[0]), ("position-only JP1 to JP5", SERIES[1]),
                      ("the control text itself", SERIES[-1])])
_, ymap = axes(svg, x, y, w, h, (0, len(G)), (lo, hi), "control text (bars mark each kind's mean)",
               "gain H (nats per adjacent pair)", xfmt=lambda v: "", yfmt=lambda v: f"{v:.2f}")
better_hint(svg, x, y, w, h, "right", label="higher gain")

step = w / len(G)
for i, (name, c) in enumerate(G.items()):
    cx = x + (i + .5) * step
    svg.text(cx, y + h + 15, name, size=11, anchor="middle", fill=INK_SOFT)
    svg.text(cx, y + 18, f"D {c['D']:+.3f}: {'pass' if c['pass'] else 'miss'}", size=12, anchor="middle", fill=INK)
    for kind, shape, color, at in (("JE", "square", SERIES[0], -28), ("JP", "diamond", SERIES[1], 28)):
        for k in range(1, 6):
            val = c["texts"][f"{kind}{k}"]["H"]
            marker(svg, shape, cx + at + 7 * (k - 3), ymap(val), color, f"{name} {kind}{k}: {val:+.3f}")
        mean = c["kinds"][kind]["mean"]
        svg.line(cx + at - 20, ymap(mean), cx + at + 20, ymap(mean), color, 2)
    marker(svg, "circle", cx, ymap(c["texts"]["X"]["H"]), SERIES[-1], f"{name}: {c['texts']['X']['H']:+.3f}")
split = x + 2 * step
svg.line(split, y, split, y + h, INK_SOFT, 1)
callout(svg, x + 2.5 * step + 28, ymap(G["position text 1"]["kinds"]["JP"]["mean"]), "right sign, short of -.05",
        dx=-6, dy=112)

print("control          D        pass   mean_JE  mean_JP  sd_JE  sd_JP")
for name, c in G.items():
    e, p = c["kinds"]["JE"], c["kinds"]["JP"]
    print(f"{name:16} {c['D']:+.4f}  {str(c['pass']):5}  {e['mean']:.4f}   {p['mean']:.4f}   {e['sd']:.4f} {p['sd']:.4f}")

height = footnote(svg, ["scripts/t1793_gate.py", "solver/ 73d38a1c", "ZL3b Currier B word counts"], host_specs(),
                  ["gate failed: no surrogate of the manuscript was solved"], y + h + 44,
                  repo_url="https://github.com/nmoinvaz/voynich-log")
(RES / "t1793_gate.svg").write_text(svg.finish(height), encoding="utf-8")
