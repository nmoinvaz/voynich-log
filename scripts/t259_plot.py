"""Plot T259: block distance vs separation inside pages, Voynich A and B with controls; prints the same numbers.
Usage: t259_plot.py OUT.svg"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from data_graphs import INK, SERIES, Svg, axes, better_hint, callout, caption, dodge_markers, footnote, host_specs, legend, marker  # noqa: E402

rd = Path(__file__).parent.parent / "results"
ORDER = [("Voynich", "Voynich"), ("Timm", "Timm generator"), ("Pliny", "Pliny (Latin herbal)"), ("CDC", "gear-hash chunks"),
         ("OU", "drift, pulled back"), ("RW", "drift, open-ended"), ("SMOOTH", "no state")]
COLOR = {k: SERIES[i] if k != "SMOOTH" else SERIES[-1] for i, (k, _) in enumerate(ORDER)}
data = {L: json.loads((rd / f"t259_{L}.json").read_text()) for L in "AB"}
lo = min(v[0] for d in data.values() for r in d["res"].values() for v in r["curve"].values())
hi = max(v[0] for d in data.values() for r in d["res"].values() for v in r["curve"].values())
ylo, yhi = min(.9, round(lo - .05, 1)), round(hi + .1, 1)

svg = Svg(980)
top = caption(svg, 16, 22, "How different two blocks of a page are, by how far apart they sit",
              "24-word blocks inside a page, paragraph first lines left out. 1.0 = no more different than shuffled words.")
svg.text(16, 54, "Controls are the German recreation with a style state that changes in the way named.", size=10)
top += 14
legend(svg, 964, top - 8, [(lab, COLOR[k]) for k, lab in ORDER[:4]])
legend(svg, 964, top + 10, [(lab, COLOR[k]) for k, lab in ORDER[4:]])
top += 24
pw, ph, gap = 380, 300, 110
print("| Layout | Text | " + " | ".join(f"s={s}" for s in range(24, 241, 24)) + " | Fit | C (words) |\n|---|---|" + "---:|" * 10 + "---|---:|")
for p, L in enumerate("AB"):
    x0 = 80 + p * (pw + gap); y0 = top + 26; res = data[L]["res"]
    svg.text(x0, y0 - 10, f"Currier {L}", size=12, fill=INK, weight="bold")
    xm, ym = axes(svg, x0, y0, pw, ph, (0, 250), (ylo, yhi), "separation between block starts (words)",
                  "difference vs shuffled (1 = none)", xfmt=lambda v: f"{v:g}", yfmt=lambda v: f"{v:.1f}")
    svg.line(x0, ym(1), x0 + pw, ym(1), INK)
    pts = {}
    for i, (k, lab) in enumerate(ORDER):
        cv = {int(s): v[0] for s, v in res[k]["curve"].items()}; pts[i] = {s: (xm(s), ym(d)) for s, d in cv.items()}
        path = " ".join(f"{'M' if j == 0 else 'L'}{xm(s):.1f},{ym(d):.1f}" for j, (s, d) in enumerate(sorted(cv.items())))
        svg.add(f'<path d="{path}" fill="none" stroke="{COLOR[k]}" stroke-width="{2.5 if k == "Voynich" else 1.5}"/>')
        f = res[k]["fit"]
        print(f"| {L} | {lab} | " + " | ".join(f"{cv[s]:.2f}" if s in cv else "" for s in range(24, 241, 24)) + f" | {f['class']} | {f['C']:.0f} |")
    for i, sp in dodge_markers(pts).items():
        k, lab = ORDER[i]; cv = {int(s): v for s, v in res[k]["curve"].items()}
        for s, (px, py) in sp.items(): marker(svg, "circle", px, py, COLOR[k], f"{lab}, {L}: {cv[s][0]:.3f} at {s} words ({cv[s][1]} pairs)")
    v = res["Voynich"]; vc = {int(s): d[0] for s, d in v["curve"].items()}; ch = data[L]["chunk"]; fx = {k: res[k]["fit"] for k in res}
    ok = fx["SMOOTH"]["class"] == "flat" and all(fx[k]["class"] == "plateau" and .5 <= fx[k]["C"] / ch <= 2 for k in ("CDC", "OU")) and fx["RW"]["class"] == "growing"
    if ok and v["fit"]["class"] == "plateau":
        s = min(vc, key=lambda s: abs(s - v["fit"]["C"])); callout(svg, xm(s), ym(vc[s]), f"Voynich levels off near {v['fit']['C']:.0f} words", dx=-20, dy=-70)
    else:
        svg.text(x0 + 80, y0 - 10, "controls failed: pages too short to judge", size=11)
    tm = {int(s): d[0] for s, d in res["Timm"]["curve"].items()}; s = max(tm)
    callout(svg, xm(s), ym(tm[s]), "Timm (copying) keeps rising", dx=-40, dy=-16)
    if p == 1: better_hint(svg, x0, y0, pw, ph, "right", label="more different")
height = footnote(svg, ["Voynich: ZL3b-n.txt (repo voynich_20261028/data)", "controls: German Bible recreation, T241/T250 settings, seeds 7-9",
                        "Timm generator", "Pliny NH 20-27", "t259_separation.py"], host_specs(),
                  ["Currier A pages are short: few pairs past 100 words"], top + 26 + ph + 50)
out = Path(sys.argv[1]); out.write_text(svg.finish(height)); print(out)
