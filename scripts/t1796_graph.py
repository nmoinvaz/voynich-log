"""T1796 graph: Chamorro-PART at the 12 settings against the IT2a A and B match bands."""
import json
from pathlib import Path

from data_graphs import (INK, INK_SOFT, SERIES, Svg, axes, callout, caption, footnote, host_specs, legend,
                         marker)

ROOT = Path(__file__).resolve().parent.parent
score = json.loads((ROOT / "results/t1796/score.json").read_text(encoding="utf-8"))
matched = sorted({m[0] for k in ("IT A", "IT B") for m in score["matches"][k]})
assert matched == ["Chamorro-PART"]
name = matched[0]
values = score["languages"][name]
where = {f"p {p} n {n}": k[-1] for k in ("IT A", "IT B") for _, p, n in score["matches"][k]}
secs = score["sections"]
SHARES = {".5": "circle", ".7": "square", ".9": "diamond"}


def band(k):
    s = secs[k]
    return dict(types=(.9 * s["types"], 1.1 * s["types"]), one=(s["one"] - .03, s["one"] + .03),
                link=(.75 * s["link"], 1.25 * s["link"]))


svg = Svg(900)
caption(svg, 16, 24, f"{name} with one main spelling per word, against the Currier A and B match bands",
        "p is the main spelling's share, the number at each point is n, spellings per word. A match is inside "
        "one section's band in both panels.")
legend(svg, 884, 62, [(f"p {p}", SERIES[i]) for i, p in enumerate(SHARES)])
XAXIS = (2200, 3800)
# callout label offsets that clear the other points and labels
OFFSETS = dict(link={"p 0.5 n 3": (-40, 40), "p 0.7 n 2": (-40, -34), "p 0.9 n 6": (-40, -34)},
               one={"p 0.5 n 3": (-20, 48), "p 0.7 n 2": (-28, 44), "p 0.9 n 6": (-36, -44)})
for row, (stat, title, yaxis, fmt) in enumerate((
        ("link", "link to the neighbor (bits)", (0, .25), lambda v: f"{v:.2f}"),
        ("one", "one-off share of types", (.63, .75), lambda v: f"{v:.2f}"))):
    top = 80 + 340 * row
    xmap, ymap = axes(svg, 80, top, 790, 280, XAXIS, yaxis, "types in 11,000 tokens", title, yfmt=fmt)
    for k in ("IT A", "IT B"):
        b = band(k)
        x0, x1 = (xmap(v) for v in b["types"])
        y1, y0 = (ymap(v) for v in b[stat])
        svg.add(f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{x1 - x0:.1f}" height="{y1 - y0:.1f}" '
                f'fill="{INK_SOFT}" fill-opacity="0.12" stroke="{INK_SOFT}" stroke-dasharray="4 3"/>')
        left = k == "IT B"
        svg.text(x0 + 6 if left else x1 - 6, y0 + 15, f"Currier {k[-1]} band", size=11, fill=INK,
                 anchor="start" if left else "end")
    for i, p in enumerate((.5, .7, .9)):
        for n in (2, 3, 4, 6):
            key = f"p {p} n {n}"
            v = values[key]
            assert XAXIS[0] <= v["types"] <= XAXIS[1] and yaxis[0] <= v[stat] <= yaxis[1], (key, v)
            x, y = xmap(v["types"]), ymap(v[stat])
            marker(svg, list(SHARES.values())[i], x, y, SERIES[i],
                   f"{key}: types {v['types']:g}, one-off {v['one']:.4f}, link {v['link']:.4f}")
            svg.text(x + 7, y - 6, str(n), size=10, fill=INK)
    for key, sec in where.items():
        v = values[key]
        x, y = xmap(v["types"]), ymap(v[stat])
        dx, dy = OFFSETS[stat][key]
        callout(svg, x, y, f"matches {sec}", dx=dx, dy=dy)

body = 80 + 340 + 280 + 46
height = footnote(svg, ["python3.14 scripts/t1796_score.py", "IT2a-n bands, medians of seeds 1787 to 1791"],
                  host_specs(), [], body, "https://github.com/nmoinvaz/voynich-log")
(ROOT / "results/t1796/chamorro.svg").write_text(svg.finish(height), encoding="utf-8")

print("| setting | types | one-off share | link | matches |")
print("|---|---:|---:|---:|---|")
for key, v in values.items():
    print(f"| {key} | {v['types']:g} | {v['one']:.4f} | {v['link']:.4f} | {where.get(key, '-')} |")
