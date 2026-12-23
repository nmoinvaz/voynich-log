"""T810: held-out accuracy, mix detection by fraction and size, and Apicius placement, from the gate files."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

out = Path(__file__).resolve().parents[1] / "results/t1239/replay"
RUNS = [(a, v) for a in ("ZL3b", "IT2a") for v in ("base", "trim", "merge")]
G = {r: json.loads((out / f"gate_{r[0]}_{r[1]}.json").read_text()) for r in RUNS}
sz = lambda r: sorted(G[r]["sizes"], key=int)
md = []
md.append("| Run | Sizes | A draws called A-like (min / mean / max) | B draws called B-like (min / mean / max) | Vulgate placed | Pliny placed | Apicius outside both (min / mean / max) | Sizes with 30% mix detected in 16 of 20 |\n|---|---:|---|---|---:|---:|---|---:|")
for r in RUNS:
    S = G[r]["sizes"]; ks = sz(r)
    f = lambda key, sub=None: [S[k][key][sub] if sub else S[k][key] for k in ks]
    mm = lambda v: f"{min(v):.3f} / {sum(v) / len(v):.3f} / {max(v):.3f}"
    c = lambda key: [S[k]["control"][key] for k in ks]
    mean = lambda v: sum(v) / len(v)
    ok = sum(S[k]["plant"]["ba"] >= 16 and S[k]["plant"]["ab"] >= 16 for k in ks)
    md.append(f"| {r[0]} {r[1]} | {len(ks)} | {mm(f('power_A'))} | {mm(f('power_B'))} | {mean(c('vulgate_A')):.3f} | {mean(c('pliny_B')):.3f} | {mm(c('apicius_out'))} | {ok} |")
r0 = ("ZL3b", "base"); S = G[r0]["sizes"]; ks = sz(r0); pick = [ks[0], ks[len(ks) // 2], ks[-1]]
md.append(f"\nMix detection, ZL3b base (share of 200 draws past the pure side's bar; the 30% row also gives the gated count of 20)\n\n| Words | Direction | 10% | 20% | 30% | 50% | 70% | 90% | 30% gated (of 20) |\n|---:|---|---:|---:|---:|---:|---:|---:|---:|")
for n in pick:
    for d, lab, key in (("ba", "B + A words", "ba"), ("ab", "A + B words", "ab")):
        sw = S[n]["sweep"]
        md.append(f"| {n} | {lab} | " + " | ".join(f"{sw[f'{x:.1f}'][d]:.2f}" for x in (.1, .2, .3, .5, .7, .9)) + f" | {S[n]['plant'][d]} |")
def lowest(r, d):
    out_ = {}
    for n in sz(r):
        sw = G[r]["sizes"][n]["sweep"]
        out_[n] = next((f for f in ("0.1", "0.2", "0.3", "0.5", "0.7", "0.9") if sw[f][d] >= .8), None)
    return out_
md.append("\nSmallest mix fraction detected in at least 80% of 200 draws, by direction (ZL3b base)\n\n| Direction | " + " | ".join(f"n={n}" for n in pick) + " |\n|---|" + "---:|" * len(pick))
for d, lab in (("ba", "B + A words"), ("ab", "A + B words")):
    lo = lowest(r0, d); md.append(f"| {lab} | " + " | ".join(str(lo[n]) for n in pick) + " |")
(out / "tables.md").write_text("\n".join(md) + "\n"); print("\n".join(md))

svg = g.Svg(900)
svg.text(18, 26, "T810 gate: a 30% mix of the other register is mostly missed, and Apicius is not reliably outside both", 17, g.INK, weight="bold")
svg.text(18, 48, "Seed 810. Left: ZL3b base, share of 200 mixed draws past the pure side's bar. Right: Latin control, Apicius draws called outside both.")
bx, by, bw, bh = 70, 90, 360, 250
xm, ym = g.axes(svg, bx, by, bw, bh, (0, 1), (0, 1), "fraction of words replaced", "share detected", xfmt=lambda v: f"{v:.1f}", yfmt=lambda v: f"{v:.1f}")
for j, n in enumerate(pick):
    for d, shape, dash in (("ba", "circle", 0), ("ab", "square", 1)):
        pts = [(0.0, 0.0)] + [(f, S[n]["sweep"][f"{f:.1f}"][d]) for f in (.1, .2, .3, .5, .7, .9)]
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]): svg.line(xm(x0), ym(y0), xm(x1), ym(y1), g.SERIES[j], 1.5)
        for f, v in pts[1:]: g.marker(svg, shape, xm(f), ym(v), g.SERIES[j], f"n={n}, {'B + A words' if d == 'ba' else 'A + B words'}, {f:.1f}: {v:.2f}")
svg.line(xm(0), ym(.8), xm(1), ym(.8), g.INK, 1)
svg.text(xm(1) - 4, ym(.8) - 5, "80% needed", 11, g.INK, anchor="end")
g.legend(svg, bx + bw, by - 10, [(f"{n} words", g.SERIES[j]) for j, n in enumerate(pick)])
svg.text(bx, by + bh + 52, "Circles: B draws with A words. Squares: A draws with B words.", 11)
cx, cy, cw, ch = 520, 90, 360, 250
allk = sorted({int(k) for r in RUNS for k in G[r]["sizes"]})
xm2, ym2 = g.axes(svg, cx, cy, cw, ch, (min(allk), max(allk)), (0, 1), "words in the draw", "Apicius draws outside both", xfmt=lambda v: f"{v:.0f}", yfmt=lambda v: f"{v:.1f}")
for j, r in enumerate(RUNS):
    pts = [(int(k), G[r]["sizes"][k]["control"]["apicius_out"]) for k in sz(r)]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]): svg.line(xm2(x0), ym2(y0), xm2(x1), ym2(y1), g.SERIES[j], 1.5)
    for n, v in pts[::4]: g.marker(svg, "circle", xm2(n), ym2(v), g.SERIES[j], f"{r[0]} {r[1]}, n={n}: {v:.2f}")
svg.line(xm2(min(allk)), ym2(.8), xm2(max(allk)), ym2(.8), g.INK, 1)
svg.text(xm2(max(allk)) - 4, ym2(.8) - 5, "80% needed", 11, g.INK, anchor="end")
g.legend(svg, cx + cw, cy - 10, [(f"{a} {v}", g.SERIES[j]) for j, (a, v) in enumerate(RUNS)])
height = g.footnote(svg, ["ZL3b-n · IT2a-n · Latin Vulgate, Pliny 20-27, Apicius", "t810_register.py gate · seed 810"], g.host_specs(),
                    ["Pilot (seed 811) saw the same failures. Apicius was the coordinator's outside control; it shares food words with Pliny."],
                    by + bh + 78, "https://github.com/nmoinvaz/voynich-log")
(out / "t810.svg").write_text(svg.finish(height))
