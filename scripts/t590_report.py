"""T590 tables and graph from the saved JSON. Usage: t590_report.py results/t590"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402

out = Path(sys.argv[1]).resolve()
load = lambda n: json.loads((out / n).read_text())
T, G, VER = load("t590.json"), load("grid.json"), load("verdict.json")
voy = T["voynich"]
XS, DOSES, FIT, SEEDS = (0.0, .1, .25, .5), (.025, .05), range(480, 483), range(950, 955)
med = statistics.median
nm = lambda x, ph, L, s: f"x{round(x * 100):03d}_h{round(ph * 1000):03d}_{L}_seed{s}"
trait = lambda k: (lambda x: x["t448"][k][0] if k == "drift" else x["t448"][k])
TRAITS = [("edge", "Edge MI", "{:+.3f}"), ("R", "R", "{:.3f}"), ("reset", "Reset", "{:.2f}"), ("wordmi", "Word MI", "{:+.3f}"),
          ("near", "Near", "{:+.1%}"), ("oneedit", "One-edit", "{:.1%}"), ("halves", "Halves", "{:+.3f}"), ("drift", "Drift rho", "{:+.2f}"),
          ("types", "Types", "{:,.0f}"), ("MF", "End lock", "{:+.3f}"), ("CV", "Length CV", "{:+.3f}"), ("Rlast", "R last", "{:+.3f}")]
EDGE = lambda x: x["gates"]["edge"]
MAIN = [("Edge excess", EDGE, "{:+.3f}"), ("Edge MI", trait("edge"), "{:+.3f}"), ("R", trait("R"), "{:.3f}"),
        ("Types per 10k", trait("types"), "{:,.0f}"), ("Singletons", lambda x: x["gates"]["single"], "{:.1%}"),
        ("Length CV", trait("CV"), "{:.3f}"), ("Split share", lambda x: x["split"], "{:.1%}"),
        ("h2 chars", lambda x: x["gates"]["h2c"], "{:.3f}"), ("h2 glyphs", lambda x: x["gates"]["h2g"], "{:.3f}"),
        ("Near excess", lambda x: x["near"], "{:+.1%}"), ("Words", lambda x: x["gates"]["tokens"], "{:,.0f}")]


def seeds(L, x, ph, ss, table): return [table[nm(x, ph, L, s)] for s in ss]


md = ["## T590: section A has its own pen habits, held out by alternate leaves", "",
      f"Verdict: **{T['verdict']}**.", "",
      "T581's scribe, x and p_h fitted per section on half 1 (every other leaf of each quire), judged on half 2. Every",
      "generated text is laid into the full section layout and measured only on the target half's pages.",
      "Plan: `plan.md`. Controls: `controls.md`. Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on).",
      "Medians over seeds (fit 480-482, verdict 950-954); the reader is the lowest.", ""]

md += ["### Verdict checks (seeds 950-954, against half 2)", "",
       "| Section | x | p_h | Tier | Edge in band | R in band | Types | Singletons | Split share | Median misses | Reader | Held |",
       "|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---|"]
for L in "AB":
    c, p, v = T["medians"][L], T["chosen"][L], voy[L]["2"]
    held = c["holds"]
    md.append(f"| {L} | {p['x']:g} | {p['ph']:g} | {p['tier']} | {c['edge_trait']}/5 | {c['R_trait']}/5 | "
              f"{c['types']:,.0f} ({c['types'] / v['t448']['types'] - 1:+.1%}) | "
              f"{c['singletons']:.1%} ({c['singletons'] / v['gates']['single'] - 1:+.1%}) | "
              f"{c['split']:.1%} ({c['split'] / v['split'] - 1:+.1%}) | {c['misses']:g} | {c['reader']:.2%} | "
              f"{'all' if all(held.values()) else 'fails ' + ', '.join(k for k, ok in held.items() if not ok)} |")

md += ["", "### Measures on half 2", "", "| Text | " + " | ".join(m[0] for m in MAIN) + " | Reader |", "|---|" + "---:|" * (len(MAIN) + 1)]
for L in "AB":
    p = T["chosen"][L]
    xs = seeds(L, p["x"], p["ph"], SEEDS, VER)
    md.append(f"| Voynich {L} half 2 | " + " | ".join(f.format(g(voy[L]["2"])) for _, g, f in MAIN) + " | - |")
    md.append(f"| Scribe {L} | " + " | ".join(f.format(med(g(x["sub"]["2"]) for x in xs)) for _, g, f in MAIN)
              + f" | {min(x['recovered'] for x in xs):.2%} |")

md += ["", "### The 12 T448 traits on half 2", "", "| Text | " + " | ".join(t[1] for t in TRAITS) + " |", "|---|" + "---:|" * len(TRAITS)]
for L in "AB":
    p = T["chosen"][L]
    xs = seeds(L, p["x"], p["ph"], SEEDS, VER)
    md.append(f"| Voynich {L} half 2 | " + " | ".join(f.format(trait(k)(voy[L]["2"])) for k, _, f in TRAITS) + " |")
    md.append(f"| Scribe {L} | " + " | ".join(f.format(med(trait(k)(x["sub"]["2"]) for x in xs)) for k, _, f in TRAITS) + " |")
md += ["", "Traits missed against half 2, per seed 950-954:", "", "| Section | Per seed |", "|---|---|"]
for L in "AB":
    p = T["chosen"][L]
    md.append(f"| {L} | " + "; ".join(", ".join(x["sub_misses"]) or "none" for x in seeds(L, p["x"], p["ph"], SEEDS, VER)) + " |")

md += ["", "### Choice of cell (fit seeds, against half 1)", "",
       "| Section | x | p_h | Edge excess | Types off | Singletons off | Edge off | Split off | Misses | Eligible | Chosen |",
       "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|"]
for L in "AB":
    for c in T["cells"][L].values():
        pick = c["x"] == T["chosen"][L]["x"] and c["ph"] == T["chosen"][L]["ph"]
        md.append(f"| {L} | {c['x']:g} | {c['ph']:g} | {c['edge']:+.3f} | {c['off_types']:.1%} | {c['off_singletons']:.1%} | "
                  f"{c['off_edge']:.1%} | {c['off_split']:.1%} | {c['misses']:g} | {'yes' if c['eligible'] else 'no'} | "
                  f"{'yes' if pick else ''} |")
md += ["", "![Edge excess against x](t590.svg)"]
tail = out / "reading.md"
if tail.exists(): md += ["", tail.read_text().rstrip()]
(out / "t590.md").write_text("\n".join(md) + "\n")
print("\n".join(md))

C = {.025: dg.SERIES[0], .05: dg.SERIES[1]}
svg = dg.Svg(860)
dg.caption(svg, 16, 24, "Edge coupling against the chance of running on",
           "Gates edge excess on the matching half's pages. Closer to the Voynich line of the same half is better.")
dg.legend(svg, 844, 66, [("p_h 0.025", C[.025]), ("p_h 0.05", C[.05]), ("Voynich", dg.INK)])
svg.text(16, 82, "circles: fit medians (half 1, bars: seed range); diamonds: chosen cell on half 2, seeds 950-954; "
                 "solid line: Voynich half 1; dashed: half 2", size=10)
vals = [EDGE(x["sub"]["1"]) for x in G.values() if "sub" in x] + [EDGE(x["sub"]["2"]) for x in VER.values() if "sub" in x]
vals += [EDGE(voy[L][h]) for L in "AB" for h in "12"]
yl = (min(vals) - .02, max(vals) + .02)
x0, w, h = 70, 320, 340
for i, L in enumerate("AB"):
    left = x0 + i * (w + 110)
    svg.text(left, 112, f"Section {L}", size=12, fill=dg.INK)
    PX, PY = dg.axes(svg, left, 124, w, h, (-.04, .54), yl, "chance of running on, x", "edge excess (bits)",
                     xfmt=lambda v: f"{v:.1f}", yfmt=lambda v: f"{v:.2f}")
    for half, dash in (("1", ""), ("2", ' stroke-dasharray="6 4"')):
        y = PY(EDGE(voy[L][half]))
        svg.add(f'<line x1="{left}" y1="{y:.1f}" x2="{left + w}" y2="{y:.1f}" stroke="{dg.INK}" stroke-width="1.2"{dash}/>')
    for j, ph in enumerate(DOSES):
        pts = []
        for x in XS:
            ys = [EDGE(r["sub"]["1"]) for r in seeds(L, x, ph, FIT, G) if "sub" in r]
            if not ys: continue
            px = PX(x) + (j - .5) * 6
            svg.line(px, PY(min(ys)), px, PY(max(ys)), C[ph], 1.5)
            pts.append((px, PY(med(ys)), x, med(ys)))
        for a, b in zip(pts, pts[1:]): svg.line(a[0], a[1], b[0], b[1], C[ph], 2)
        for px, py, x, v in pts: dg.marker(svg, "circle", px, py, C[ph], f"{L} x {x:g} p_h {ph:g}: {v:+.3f} on half 1")
    p = T["chosen"][L]
    ys = [EDGE(r["sub"]["2"]) for r in seeds(L, p["x"], p["ph"], SEEDS, VER) if "sub" in r]
    px, py = PX(p["x"]) + 12, PY(med(ys))
    svg.line(px, PY(min(ys)), px, PY(max(ys)), C[p["ph"]], 1.5)
    dg.marker(svg, "diamond", px, py, C[p["ph"]], f"{L} chosen x {p['x']:g} p_h {p['ph']:g}: {med(ys):+.3f} on half 2")
    right = p["x"] < .25
    above = med(ys) > EDGE(voy[L]["2"])
    dg.callout(svg, px, py, f"chosen {med(ys):+.3f}", dx=36 if right else -36, dy=-34 if above else 34)
height = dg.footnote(svg, ["scripts/t590_section_leaves.py on T588 and T581", "Latin Bible, first 56,000 letters"],
                     dg.host_specs(), ["not a blind design: every habit was known"], 510, "github.com/nmoinvaz/voynich-log")
(out / "t590.svg").write_text(svg.finish(height))
