"""T580 tables and graph. Usage: t580_report.py results/t580 REPO BIBLES DL"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402

out = Path(sys.argv[1]).resolve(); RES = out.parent
load = lambda p: json.loads(p.read_text())
T = load(out / "t580.json"); voy = T["voynich"]; X, PH = T["chosen"]["x"], T["chosen"]["ph"]
G, VER = load(out / "grid.json"), load(out / "verdict.json")
G9, V9, T9 = load(RES / "t579/grid.json"), load(RES / "t579/verdict.json"), load(RES / "t579/t579.json")
V72 = load(RES / "t572/verdict.json")
argv, sys.argv = sys.argv, ["", sys.argv[2], sys.argv[3], ".", sys.argv[4]]
import t448_abbreviated_latin as T448  # noqa: E402
T448.mx.setup(argv[2], argv[4])
sys.argv = argv

XS, DOSES, FIT, SEEDS = (.1, .25, .5), (.05, .1), range(480, 483), range(900, 905)
med = statistics.median
nm = lambda x, ph, L, s: f"x{round(x * 100):03d}_h{round(ph * 1000):03d}_{L}_seed{s}"
trait = lambda k: (lambda x: x["t448"][k][0] if k == "drift" else x["t448"][k])
TRAITS = [("edge", "Edge MI", "{:+.3f}"), ("R", "R", "{:.3f}"), ("reset", "Reset", "{:.2f}"), ("wordmi", "Word MI", "{:+.3f}"),
          ("near", "Near", "{:+.1%}"), ("oneedit", "One-edit", "{:.1%}"), ("halves", "Halves", "{:+.3f}"), ("drift", "Drift rho", "{:+.2f}"),
          ("types", "Types", "{:,.0f}"), ("MF", "End lock", "{:+.3f}"), ("CV", "Length CV", "{:+.3f}"), ("Rlast", "R last", "{:+.3f}")]
EDGE, SINGLE, TYPES = lambda x: x["gates"]["edge"], lambda x: x["gates"]["single"], trait("types")
MAIN = [("Edge excess", EDGE, "{:+.3f}"), ("Edge MI", trait("edge"), "{:+.3f}"), ("R", trait("R"), "{:.3f}"),
        ("Types per 10k", TYPES, "{:,.0f}"), ("Singletons", SINGLE, "{:.1%}"), ("Length CV", trait("CV"), "{:.3f}"),
        ("Mean length", lambda x: x["mean_len"], "{:.2f}"), ("Split share", lambda x: x["split"], "{:.1%}"),
        ("h2 chars", lambda x: x["gates"]["h2c"], "{:.3f}"), ("h2 glyphs", lambda x: x["gates"]["h2g"], "{:.3f}"),
        ("Near excess", lambda x: x["near"], "{:+.1%}")]
for L in "AB":
    words = T448.SC.words(T448.SC.structure(L))
    voy[L]["mean_len"] = sum(map(len, words)) / len(words)
misses = lambda x, L: T448.misses(x["t448"], voy[L]["t448"])
half = lambda x, k: x["pen"]["half_units"].get(k, 0) / sum(x["pen"]["half_units"].values())

groups = [(f"B x {x:g} p_h {p}, fit", "B", [G[nm(x, p, "B", s)] for s in FIT]) for x in XS for p in DOSES]
groups += [(f"{L} x {X:g} p_h {PH}, verdict", L, [VER[nm(X, PH, L, s)] for s in SEEDS]) for L in "BA"]
CAP9 = T9["chosen"]["ph"]
ref = [(f"T579 B cap {c} p_h {p}, fit", "B", [G9[f"k{c}_h{round(p * 1000):03d}_B_seed{s}"] for s in FIT]) for c in (2, 3) for p in DOSES]
ref += [(f"T579 {L} cap 2 p_h {CAP9}, verdict", L, [V9[f"k2_h{round(CAP9 * 1000):03d}_{L}_seed{s}"] for s in range(890, 895)]) for L in "BA"]
ref += [(f"T572 {L} no cap p_h 0.1, verdict", L, [V72[f"h100_{L}_seed{s}"] for s in range(850, 855)]) for L in "BA"]


def row(label, L, xs, extra=True):
    cells = [f.format(med(map(g, xs))) if all("mean_len" in x for x in xs) or n != "Mean length" else "-" for n, g, f in MAIN]
    tail = f" | {med(len(misses(x, L)) for x in xs):g} | {min(x['recovered'] for x in xs):.2%} |"
    return f"| {label} | " + " | ".join(cells) + tail


md = ["## T580: he lifts after one pair as a rule, but now and then runs on to a third unit", "",
      "T579's scribe (four tables, p_f .85, p_o .3, p_h inside an entry, no run-together words). A written word stops at two",
      "half-units; with chance x its limit is raised to three. Plan: `plan.md`. Controls: `controls.md`.",
      "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.",
      "Medians over seeds (B fit 480-482, verdict 900-904); the reader is the lowest. Mean length is in glyphs per written word.", "",
      f"Verdict: **{T['verdict']}**; x {X:g}, p_h {PH} (tier: {T['tier']}).", "",
      "### Choice of cell (B fit)", "",
      "| x | p_h | Types off | Singletons off | Edge off | Split off | Misses | Reader | Eligible (edge 20%, split 15%) | All four within 25% |",
      "|---:|---:|---:|---:|---:|---:|---:|---:|---|---|"]
md += [f"| {c['x']} | {c['ph']} | {c['off_types']:.1%} | {c['off_singletons']:.1%} | {c['off_edge']:.1%} | {c['off_split']:.1%} | "
       f"{c['misses']:g} | {c['reader']:.2%} | {'yes' if c['eligible'] else 'no'} | {'yes' if c['near_all'] else 'no'} |"
       for c in T["cells"].values()]
md += ["", "### Measures", "", "| Text | " + " | ".join(m[0] for m in MAIN) + " | Misses | Reader |", "|---|" + "---:|" * (len(MAIN) + 2)]
md += [f"| Voynich {L} | " + " | ".join(f.format(g(voy[L])) for _, g, f in MAIN) + " | - | - |" for L in "BA"]
md += [row(*g) for g in groups] + [row(*g) for g in ref]

md += ["", "### Written words by half-units", "", "Share of written words, medians over seeds. Draws and run-ons are counts per text.", "",
       "| Text | 1 | 2 | 3 | Limit bit | Ran on |", "|---|---:|---:|---:|---:|---:|"]
for label, _, xs in groups:
    md.append(f"| {label} | " + " | ".join(f"{med(half(x, k) for x in xs):.1%}" for k in "123")
              + f" | {med(x['pen'].get('limit bit', 0) for x in xs):,.0f} | {med(x['pen'].get('ran on', 0) for x in xs):,.0f} |")

md += ["", "### The 12 T448 traits", "", "| Text | " + " | ".join(t[1] for t in TRAITS) + " |", "|---|" + "---:|" * len(TRAITS)]
md += [f"| Voynich {L} | " + " | ".join(f.format(trait(k)(voy[L])) for k, _, f in TRAITS) + " |" for L in "BA"]
md += [f"| {label} | " + " | ".join(f.format(med(map(trait(k), xs))) for k, _, f in TRAITS) + " |" for label, _, xs in groups]
md += ["", "### Traits missed, per seed", "", "| Text | Per seed |", "|---|---|"]
md += [f"| {label} | " + "; ".join(", ".join(misses(x, L)) or "none" for x in xs) + " |" for label, L, xs in groups]

md += ["", "### Verdict checks (seeds 900-904)", "",
       "| Section | Edge in band | R in band | Types | Singletons | Split share | Median misses | Held |", "|---|---:|---:|---:|---:|---:|---:|---|"]
for L in "BA":
    c = T["medians"][L]
    md.append(f"| {L} | {c['edge_trait']}/5 | {c['R_trait']}/5 | {c['types']:,.0f} ({c['types'] / voy[L]['t448']['types'] - 1:+.1%}) | "
              f"{c['singletons']:.1%} ({c['singletons'] / SINGLE(voy[L]) - 1:+.1%}) | "
              f"{c['split']:.1%} ({c['split'] / voy[L]['split'] - 1:+.1%}) | {c['misses']:g} | "
              f"{', '.join(k for k, v in c['holds'].items() if v) or 'none'} |")
tail = out / "reading.md"
if tail.exists(): md += ["", tail.read_text().rstrip()]
(out / "t580.md").write_text("\n".join(md) + "\n")
print("\n".join(md))

m = lambda g, xs: med(map(g, xs))
S9 = {L: next(xs for label, l, xs in ref if l == L and "cap 2" in label and "verdict" in label) for L in "BA"}
S72 = {L: next(xs for label, l, xs in ref if l == L and "T572" in label) for L in "BA"}
S80 = {L: [VER[nm(X, PH, L, s)] for s in SEEDS] for L in "BA"}
S93 = next(xs for label, _, xs in ref if label == f"T579 B cap 3 p_h {PH}, fit")
GREY, CAP2, CAP3, NEW, VOY = dg.SERIES[-1], dg.SERIES[1], dg.SERIES[3], dg.SERIES[0], dg.SERIES[2]
SHAPE = {"B": "circle", "A": "square"}
svg = dg.Svg(960)
dg.caption(svg, 16, 24, "A written word that stops at one pair, and now and then runs on",
           "Medians over seeds. Closer to the Voynich of the same shape is better.")
dg.legend(svg, 944, 62, [("T572 no cap", GREY), ("T579 cap 2", CAP2), ("T579 cap 3", CAP3), ("T580", NEW), ("Voynich", VOY)])
svg.text(16, 82, "circle: section B; square: section A (held out); T579 cap 3 has B fit texts only", size=11, fill=dg.INK_SOFT)

pts = [(n, c, L, m(TYPES, xs[L]), m(SINGLE, xs[L])) for n, c, xs in (("T572", GREY, S72), ("T579 cap 2", CAP2, S9), ("T580", NEW, S80)) for L in "BA"]
pts += [("T579 cap 3", CAP3, "B", m(TYPES, S93), m(SINGLE, S93))]
pts += [("Voynich", VOY, L, TYPES(voy[L]), SINGLE(voy[L])) for L in "BA"]
x0, y0, w, h = 70, 122, 370, 330
svg.text(x0, y0 - 12, "One-off words against word types", size=12, fill=dg.INK)
xl = (min(p[3] for p in pts) - 150, max(p[3] for p in pts) + 150)
yl = (min(p[4] for p in pts) - .03, max(p[4] for p in pts) + .03)
PX, PY = dg.axes(svg, x0, y0, w, h, xl, yl, "word types per 10k tokens (count)", "singletons (% of types)",
                 xfmt=lambda v: f"{v:,.0f}", yfmt=lambda v: f"{v:.0%}")
for n, c, L, a, b in pts:
    dg.marker(svg, SHAPE[L], PX(a), PY(b), c, f"{n}, {L}: {a:,.0f} types, {b:.1%} singletons")
for L, dx, dy in (("B", 20, 30), ("A", -20, -22)):
    dg.callout(svg, PX(TYPES(voy[L])), PY(SINGLE(voy[L])), f"Voynich {L}", dx=dx, dy=dy)
dg.callout(svg, PX(m(TYPES, S80["B"])), PY(m(SINGLE, S80["B"])), "T580 B", dx=20, dy=26)

x0 = 540
svg.text(x0, y0 - 12, "Edge coupling against the chance of running on", size=12, fill=dg.INK)
cap = lambda c, p: m(EDGE, next(xs for label, _, xs in ref if label == f"T579 B cap {c} p_h {p}, fit"))
lines = {p: [(0, cap(2, p)), *((x, m(EDGE, [G[nm(x, p, "B", s)] for s in FIT])) for x in XS), (1, cap(3, p))] for p in DOSES}
extra = [EDGE(voy["B"]), EDGE(voy["A"]), m(EDGE, S72["B"]), m(EDGE, S72["A"]), m(EDGE, S9["A"]), m(EDGE, S80["A"])]
vals = [v for l in lines.values() for _, v in l] + extra
PX, PY = dg.axes(svg, x0, y0, 370, h, (-.06, 1.06), (min(vals) - .02, max(vals) + .02), "x, chance of running on to a third unit",
                 "edge excess (bits)", xfmt=lambda v: f"{v:g}", yfmt=lambda v: f"{v:+.2f}")
for L in "BA":
    svg.line(x0, PY(EDGE(voy[L])), x0 + 370, PY(EDGE(voy[L])), VOY, 1.5)
    svg.text(x0 + 366, PY(EDGE(voy[L])) - 4, f"Voynich {L}", size=11, anchor="end")
for p, pts_ in lines.items():
    for (a, u), (b, v) in zip(pts_, pts_[1:]):
        svg.line(PX(a), PY(u), PX(b), PY(v), NEW, 2 if p == PH else 1)
    for x, v in pts_:
        dg.marker(svg, "circle", PX(x), PY(v), CAP2 if x == 0 else CAP3 if x == 1 else NEW, f"B fit, x {x:g}, p_h {p}: {v:+.3f}")
    svg.text(PX(1) - 8, PY(pts_[-1][1]) - 8, f"p_h {p}", size=11, anchor="end")
for L in "BA":
    dg.marker(svg, SHAPE[L], PX(0) + 10, PY(m(EDGE, S72[L])), GREY, f"T572 verdict {L}, no cap: {m(EDGE, S72[L]):+.3f}")
dg.marker(svg, "square", PX(0), PY(m(EDGE, S9["A"])), CAP2, f"T579 verdict A, cap 2: {m(EDGE, S9['A']):+.3f}")
dg.marker(svg, "square", PX(X), PY(m(EDGE, S80["A"])), NEW, f"T580 verdict A, x {X:g}: {m(EDGE, S80['A']):+.3f}")
height = dg.footnote(svg, ["scripts/t580_soft_cap_run_on.py on T579 and T572", "Latin Bible, first 56,000 letters"], dg.host_specs(),
                     ["not a blind design: every habit was known"], 500, "github.com/nmoinvaz/voynich-log")
(out / "t580.svg").write_text(svg.finish(height))
