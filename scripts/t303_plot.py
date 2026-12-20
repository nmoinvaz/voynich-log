"""Plot T303: partner-leaf excess vs nesting slope, Voynich against the scribe under three writing orders; prints the same numbers.
Usage: t303_plot.py OUT.svg"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from data_graphs import INK, INK_SOFT, SERIES, Svg, axes, better_arrow, better_hint, callout, caption, dodge_markers, footnote, host_specs, marker  # noqa: E402

rd = Path(__file__).parent.parent / "results"
VCI = (-16.59, -7.72)
GROUPS = [("Voynich", "unknown", SERIES[0]), ("scribe, nesting order", "nesting order", SERIES[1]),
          ("scribe, loose sheets in shuffled order", "sheets as units, shuffled", SERIES[2]), ("scribe, binding order", "binding order", SERIES[-1])]

pts = {name: [] for name, _, _ in GROUPS}
for ln in (rd / "t303.md").read_text().splitlines():
    c = [x.strip() for x in ln.strip("|").split("|")]
    if len(c) != 5 or c[0] not in ("Voynich", "Scribe"): continue
    for name, order, _ in GROUPS:
        if (c[0] == "Voynich") == (name == "Voynich") and c[1] == order: pts[name].append((c[2], float(c[3]), float(c[4])))

print("| Text | Seed | Partner-leaf excess (d2 x 1000) | Nesting slope (d2 x 1000 per sheet) |\n|---|---:|---:|---:|")
for name, _, _ in GROUPS:
    for seed, x, y in pts[name]: print(f"| {name} | {seed} | {x:+.2f} | {y:+.3f} |")

svg = Svg(900)
top = caption(svg, 16, 22, "Each sheet was written as one unit, but a quire's neighboring sheets were not written in sequence",
              "Size-free style distance between pages. Left: a sheet's two leaves alike beyond their binding distance. Up: neighboring sheets alike. Scribe seeds 21-25.")
x0, y0, pw, ph = 90, top + 20, 690, 380
xm, ym = axes(svg, x0, y0, pw, ph, (-26, 6), (-8, 14), "partner-leaf excess over binding-distance prediction (d2 x 1000)",
              "nesting slope (d2 x 1000 per sheet)", xfmt=lambda v: f"{v:+.0f}" if v else "0", yfmt=lambda v: f"{v:+.0f}" if v else "0")
svg.line(xm(0), y0, xm(0), y0 + ph, INK_SOFT); svg.line(x0, ym(0), x0 + pw, ym(0), INK_SOFT)
vx_, vy_ = pts["Voynich"][0][1:]
svg.line(xm(VCI[0]), ym(vy_), xm(VCI[1]), ym(vy_), SERIES[0], 2)
for e in VCI: svg.line(xm(e), ym(vy_) - 5, xm(e), ym(vy_) + 5, SERIES[0], 2)
place = {i: {s: (xm(x), ym(y)) for s, x, y in pts[name]} for i, (name, _, _) in enumerate(GROUPS)}
for i, sp in dodge_markers(place).items():
    name, _, color = GROUPS[i]; vals = {s: (x, y) for s, x, y in pts[name]}
    for s, (px, py) in sp.items():
        x, y = vals[s]; tip = f"{name}{'' if s == '-' else f', seed {s}'}: partner excess {x:+.1f}, nesting slope {y:+.2f}"
        marker(svg, "diamond" if name == "Voynich" else "circle", px, py, color, tip)
callout(svg, xm(vx_), ym(vy_), f"Voynich {vx_:+.1f}, {vy_:+.1f}", dx=40, dy=-62)
nx = sum(x for _, x, _ in pts["scribe, nesting order"]) / 5; ny = sum(y for _, _, y in pts["scribe, nesting order"]) / 5
svg.text(xm(nx) + 70, ym(ny) - 26, "written sheet after sheet in nesting order", size=11, fill=INK)
svg.text(xm(1.5), ym(-6.4), "written in binding order", size=11, fill=INK, anchor="middle")
svg.text(xm(-17), ym(-7.4), "loose sheets written in shuffled order", size=11, fill=INK)
better_hint(svg, x0, y0, pw, ph, "right", label="neighbors alike")
better_arrow(svg, x0 + 170, y0 + ph - 18, x0 + 40, y0 + ph - 18, label="partners alike")
height = footnote(svg, ["Voynich: ZL3b-n.txt", "t301_partner_d2.py (CI: 2000 sheet resamples)", "t300_nest2.py", "t303_sheet_map.py (T287 scribe, seeds 21-25)"],
                  host_specs(), [], y0 + ph + 50)
out = Path(sys.argv[1]); out.write_text(svg.finish(height)); print(out)
