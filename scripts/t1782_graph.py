"""Median G of the deciding languages, ranked, with IT2a A and B beside them, from score.json."""
import json, sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent))
from data_graphs import (INK_SOFT, SERIES, Svg, axes, better_hint, callout, footnote,  # noqa: E402
                         host_specs, legend, marker)

RES = Path(__file__).resolve().parent.parent / "results/t1782"
D = json.loads((RES / "score.json").read_text())
langs = sorted(((v["median"], n) for n, v in D["languages"].items() if v["deciding"]), reverse=True)

svg = Svg(900)
x, y, w, h = 70, 92, 740, 420
svg.text(16, 24, "Under the same merge, does IT2a keep more of its word link than languages do?", size=15,
         fill="#0b0b0b")
svg.text(16, 42, "G = link after the merge / link before. About 62.5% of word types are removed in every text.", size=11)
legend(svg, x + w, 66, [("language, median of 5 seeds", SERIES[0]), ("IT2a, one seed", SERIES[1]),
                        ("IT2a, median of 5 seeds", SERIES[2])])
xmap, ymap = axes(svg, x, y, w, h, (0, 80), (0.3, 1.1), "deciding languages, ranked by median G",
                  "G (link after / link before)", xfmt=lambda v: f"{v:.0f}" if v <= 60 else "",
                  yfmt=lambda v: f"{v:.1f}")
for value, label, dx, dy in ((D["p95"], f"95th percentile {D['p95']:.3f}", 300, -5),
                            (D["median"], f"median {D['median']:.3f}", 6, 14)):
    svg.add(f'<line x1="{x}" y1="{ymap(value):.1f}" x2="{x + w}" y2="{ymap(value):.1f}" stroke="{INK_SOFT}" '
            f'stroke-width="1" stroke-dasharray="6 4"/>')
    svg.text(x + dx, ymap(value) + dy, label, size=10)
for rank, (g, name) in enumerate(langs, 1):
    marker(svg, "circle", xmap(rank), ymap(g), SERIES[0], f"{name}: G {g:.3f}")
for column, key in ((70, "IT A"), (76, "IT B")):
    v = D["voynich"][key]
    for seed, cell in v["seeds"].items():
        marker(svg, "circle", xmap(column) - 7, ymap(cell["G"]), SERIES[1], f"{key}, seed {seed}: G {cell['G']:.3f}")
    marker(svg, "diamond", xmap(column) + 7, ymap(v["median"]), SERIES[2], f"{key} median: G {v['median']:.3f}")
    svg.text(xmap(column), y + h - 8, key, size=11, anchor="middle", fill="#0b0b0b")
a, b = (D["voynich"][k]["median"] for k in ("IT A", "IT B"))
callout(svg, xmap(70) + 7, ymap(a), f"A {a:.3f}", dx=-40, dy=44)
callout(svg, xmap(76) + 7, ymap(b), f"B {b:.3f}", dx=-36, dy=-52)
callout(svg, xmap(1), ymap(langs[0][0]), f"{langs[0][1]} {langs[0][0]:.2f}, the only one above 1", dx=60, dy=4)
better_hint(svg, x, y, w, h, where="right", label="more link kept")
height = footnote(svg, ["scripts/t1782_score.py, plan at bd5cb64b", "IT2a paragraph text and Bible texts"],
                  host_specs(), [], y + h + 44, repo_url="https://github.com/nmoinvaz/voynich-log")
(RES / "t1782.svg").write_text(svg.finish(height), encoding="utf-8")

print("| Text | Median G |\n|---|---:|")
for name, g in (("IT A", a), ("IT B", b), ("language median", D["median"]), ("language 95th percentile", D["p95"])):
    print(f"| {name} | {g:.4f} |")
