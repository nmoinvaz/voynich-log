"""G against the share of types the merge removes, with the two IT2a bands, from score.json.
Usage: python3.14 -B -s scripts/t1789_graph.py"""
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1789_lib as T  # noqa: E402
from data_graphs import (INK, SERIES, Svg, axes, better_hint, callout, footnote, host_specs,  # noqa: E402
                         legend, marker)

D = json.loads((T.OUT / "score.json").read_text())
COLOR = {"A": SERIES[0], "B": SERIES[1]}
SHAPE = {"A": "circle", "B": "square"}
PAIRED = {"T466": (9, -10), "T544": (9, -9), "T546": (9, 16)}
LABEL = {("T213", "A"): (9, 16), ("T213", "B"): (-9, 16), ("T333", "A"): (-9, 4), ("T333", "B"): (9, 14),
         ("T335", "A"): (9, 4), ("T335", "B"): (9, 14), ("T467", "A"): (-9, 16), ("T467", "B"): (-9, -8),
         ("T486", "A"): (9, 8), ("T486", "B"): (9, 4), ("T530", "A"): (9, 16), ("T530", "B"): (-9, 16)}

x, y, w, h = 70, 84, 800, 500
svg = Svg(920)
svg.text(16, 24, "Do the codebook models reproduce the Voynich's merge signature?", size=15, fill=INK)
svg.text(16, 42, "Median of generator seeds 1 to 5, bars show their range. A text matches a section when it falls inside that box.", size=11)
legend(svg, 904, 64, [("model, section A", COLOR["A"]), ("model, section B", COLOR["B"]),
                      ("Voynich: ◆ IT2a, ✚ ZL3b", SERIES[2]), ("Timm", SERIES[3]), ("Naibbe", SERIES[-1])])
xmap, ymap = axes(svg, x, y, w, h, (40, 85), (0.15, 8, "log"), "word types removed by the merge (%)",
                  "G (link after / link before, log scale)", xfmt=lambda v: f"{v:.0f}", yfmt=lambda v: f"{v:g}")
for s, ref in T.IT2A.items():
    g, r = ref["G"], 100 * ref["removed"]
    left, right, top, bottom = xmap(r - 10), xmap(r + 10), ymap(1.25 * g), ymap(.75 * g)
    svg.add(f'<rect x="{left:.1f}" y="{top:.1f}" width="{right - left:.1f}" height="{bottom - top:.1f}" fill="{COLOR[s]}" '
            f'fill-opacity="0.08" stroke="{COLOR[s]}" stroke-width="1" stroke-dasharray="6 4"/>')
    if s == "A": svg.text(left + 4, top - 5, "A band", size=10)
    else: svg.text(left + 4, bottom + 13, "B band", size=10)
print(f"{'text':8} {'sec':3} {'G':>6} {'removed':>8}")
for row in D["rows"]:
    m, s, g, r = row["model"], row["section"], row["G"], 100 * row["removed"]
    lo, hi = row["G_range"]
    svg.line(xmap(r), ymap(lo), xmap(r), ymap(hi), COLOR[s], 1.5)
    marker(svg, SHAPE[s], xmap(r), ymap(g), COLOR[s], f"{m} {s}: G {g:.3f} ({lo:.3f} to {hi:.3f}), removed {r:.1f}%")
    if (m, s) in LABEL:
        dx, dy = LABEL[m, s]
        svg.text(xmap(r) + dx, ymap(g) + dy, f"{m} {s}", size=10, anchor="start" if dx > 0 else "end")
    elif s == "A":
        dx, dy = PAIRED[m]
        svg.text(xmap(r) + dx, ymap(g) + dy, f"{m} A, B", size=10)
    print(f"{m:8} {s:3} {g:6.3f} {r:7.1f}%")
for name, shape, color in (("Timm", "diamond", SERIES[3]), ("Naibbe", "diamond", SERIES[-1])):
    v = D["other_median"][name]
    marker(svg, shape, xmap(100 * v["removed"]), ymap(v["G"]), color, f"{name}: G {v['G']:.3f}, removed {100 * v['removed']:.1f}%")
    print(f"{name:8} {'-':3} {v['G']:6.3f} {100 * v['removed']:7.1f}%")
v = D["other_median"]["Naibbe"]
svg.text(xmap(100 * v["removed"]) - 9, ymap(v["G"]) + 4, "Naibbe", size=10, anchor="end")
for s, ref in T.IT2A.items():
    for name, shape, g, r in (("IT2a", "diamond", ref["G"], 100 * ref["removed"]),
                              ("ZL3b", "cross", D["zl"][s]["G"], 100 * D["zl"][s]["removed"])):
        marker(svg, shape, xmap(r), ymap(g), SERIES[2], f"Voynich {name} {s}: G {g:.3f}, removed {r:.1f}%")
        print(f"{name:8} {s:3} {g:6.3f} {r:7.1f}%")
    svg.text(xmap(100 * ref["removed"]) + 9, ymap(ref["G"]) - 5, f"IT2a {s}", size=10)
rows = {(r["model"], r["section"]): r for r in D["rows"]}
t = D["other_median"]["Timm"]
callout(svg, xmap(100 * rows["T213", "B"]["removed"]), ymap(rows["T213", "B"]["G"]), "T213 matches B only", dx=20, dy=-80)
callout(svg, xmap(100 * rows["T467", "A"]["removed"]), ymap(rows["T467", "A"]["G"]), "T467 matches A only", dx=-20, dy=-112)
callout(svg, xmap(100 * t["removed"]), ymap(t["G"]), "Timm, no plaintext, matches B", dx=30, dy=110)
better_hint(svg, x, y, w, h, where="right", label="more gain")
height = footnote(svg, ["scripts/t1789_score.py, plan at 5331ac84", "bands from IT2a (T1776)", "first 11,000 words per text"],
                  host_specs(), ["T333 A's link before the merge is about .01, so its G is unstable"], y + h + 44,
                  repo_url="https://github.com/nmoinvaz/voynich-log")
(T.OUT / "t1789.svg").write_text(svg.finish(height), encoding="utf-8")
