"""Draw both gate graphs from the stored results. Usage: t460_graph.py WT"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from data_graphs import (INK, SERIES, Svg, axes, better_arrow, callout, caption, footnote, host_specs,  # noqa: E402,F401
                         legend, marker)

GROUPS = [("Voynich", SERIES[0], "circle"), ("Timm", SERIES[1], "square"), ("Naibbe", SERIES[2], "diamond"),
          ("Latin abbreviated", SERIES[3], "triangle"), ("plain Latin, Italian", SERIES[9], "circle")]
REPO = "github.com/nmoinvaz/voynich-log"


def group(name):
    if name.startswith(("Voynich", "IT2a", "GC2a")): return GROUPS[0]
    if name.startswith("Timm"): return GROUPS[1]
    if name == "Naibbe": return GROUPS[2]
    return GROUPS[3] if name.endswith(("light", "heavy")) else GROUPS[4]


def band(svg, x0, x1, y0, y1):
    svg.add(f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{x1 - x0:.1f}" height="{y1 - y0:.1f}" fill="{SERIES[0]}" fill-opacity="0.12"/>')


def h2_graph(res, out):
    svg = Svg(1040)
    legend(svg, 1020, 22, [(g[0], g[1]) for g in GROUPS])
    svg.text(16, 22, "Conditional character entropy h2 against H1", size=14, fill=INK)
    labels = {"Voynich ZL": (-30, 22, "end"), "GC2a (v101)": (8, -6, "start"), "Naibbe": (-8, -8, "end"),
              "Latin Bible plain": (8, 4, "start"), "Latin Pliny plain": (8, -4, "start"), "Italian Bible plain": (-9, 4, "end"),
              "Latin Bible heavy": (-9, 4, "end"), "Latin Pliny heavy": (-9, -3, "end")}
    for k, (alpha, title) in enumerate((("single", "EVA single characters"), ("glyph", "EVA glyph tokens"))):
        x = 70 + k * 505
        caption(svg, x, 46, title, "shaded: h2 within .15 bit of Voynich ZL (the gate); bits per symbol")
        xm, ym = axes(svg, x, 80, 420, 380, (1.8, 4.0), (3.6, 4.7), "h2 (bits)", "H1 (bits)",
                      xfmt=lambda v: f"{v:.1f}", yfmt=lambda v: f"{v:.1f}")
        v = res["Voynich ZL"][alpha][1]
        band(svg, xm(v - .15), xm(v + .15), 80, 460)
        for name, r in res.items():
            h1, h2 = r[alpha][0], r[alpha][1]; g = group(name)
            marker(svg, g[2], xm(h2), ym(h1), g[1], f"{name}: h2 {h2:.3f}, H1 {h1:.3f} ({r['n']:,} tokens)")
            if name in labels:
                dx, dy, anchor = labels[name]
                svg.text(xm(h2) + dx, ym(h1) + dy, name.replace("Voynich ZL", "Voynich (ZL, IT2a)"), size=10, anchor=anchor)
    height = footnote(svg, ["scripts/t460_h2.py, ZL3b, IT2a, GC2a paragraph text", "Latin and Italian in their own letters"],
                      host_specs(), [], 500, REPO)
    out.write_text(svg.finish(height))


def tables(path):
    """{section title: {text: (n, edge, voynich edge, singletons, voynich singletons)}} from gates.md."""
    out, cur = {}, None
    for line in path.read_text().splitlines():
        if line.startswith("### "): cur = out.setdefault(line[4:], {})
        elif cur is not None and line.startswith("| ") and not line.startswith("| Text"):
            c = [x.strip() for x in line.strip("|").split("|")]
            cur[c[0]] = (int(c[2].replace(",", "")), *map(float, c[3:7]))
    return out


def gate_graph(T, out):
    svg = Svg(1040)
    legend(svg, 1020, 22, [(g[0], g[1]) for g in GROUPS])
    svg.text(16, 22, "Edge MI against singleton share", size=14, fill=INK)
    labels = {"Voynich ZL": "Voynich ZL", "GC2a (v101)": "GC2a", "Voynich ZL B": "Currier B", "Timm": "Timm", "Naibbe": "Naibbe",
              "Latin Bible heavy": "Bible heavy", "Latin Pliny heavy": "Pliny heavy", "Italian Bible plain": "Italian"}
    panels = (("10,000 tokens each", "Against ZL all at 10,000 tokens", None),
              ("34,737 tokens (only texts that long)", "Against ZL all (verdict)", 34737))
    for k, (title, key, need) in enumerate(panels):
        x = 70 + k * 505
        caption(svg, x, 46, title, "shaded: both measures within 25% of Voynich ZL (the gate)")
        xm, ym = axes(svg, x, 80, 420, 380, (.3, .9), (0, .3), "singleton share of word types",
                      "edge MI excess (bits)", xfmt=lambda v: f"{v:.0%}", yfmt=lambda v: f"{v:.2f}")
        ve, vs = T[key]["Voynich ZL"][2], T[key]["Voynich ZL"][4]
        band(svg, xm(vs * .75), xm(min(.9, vs * 1.25)), ym(ve * 1.25), ym(ve * .75))
        for name, (n, e, _, s, _) in T[key].items():
            if need and n != need: continue
            g = group(name)
            marker(svg, g[2], xm(s), ym(e), g[1], f"{name}: edge MI {e:.3f}, singletons {s:.1%} ({n:,} tokens)")
            if name in labels:
                left = name in ("Italian Bible plain", "Latin Bible heavy")
                svg.text(xm(s) + (-9 if left else 8), ym(e) + (16 if name == "Voynich ZL" else -6 if name == "GC2a (v101)" else 4), labels[name],
                         size=10, anchor="end" if left else "start")
    height = footnote(svg, ["scripts/t456_gates.py, ZL3b paragraph text", "edge MI: 100 within-line shuffles"],
                      host_specs(), [], 500, REPO)
    out.write_text(svg.finish(height))


if __name__ == "__main__":
    wt = Path(sys.argv[1])
    res = json.loads((wt / "results/t460/h2.json").read_text())
    h2_graph(res, wt / "results/t460/h2_h1.svg")
    gate_graph(tables(wt / "results/t456/gates.md"), wt / "results/t456/gates.svg")
    print("| Text | h2 single | H1 single | h2 glyph | H1 glyph |\n|---|---:|---:|---:|---:|")
    for n, r in res.items():
        print(f"| {n} | {r['single'][1]:.3f} | {r['single'][0]:.3f} | {r['glyph'][1]:.3f} | {r['glyph'][0]:.3f} |")
