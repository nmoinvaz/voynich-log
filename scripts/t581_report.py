"""T581 tables and graph. Usage: t581_report.py results/t581 REPO BIBLES DL"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402

out = Path(sys.argv[1]).resolve(); RES = out.parent
load = lambda p: json.loads(p.read_text())
T = load(out / "t581.json"); voy = T["voynich"]; X, PH = T["chosen"]["x"], T["chosen"]["ph"]
G, VER = load(out / "grid.json"), load(out / "verdict.json")
argv, sys.argv = sys.argv, ["", sys.argv[2], sys.argv[3], ".", sys.argv[4]]
import t448_abbreviated_latin as T448  # noqa: E402
T448.mx.setup(argv[2], argv[4])
sys.argv = argv

XS, DOSES, FIT, SEEDS = (.5, .75), (.025, .0375), range(480, 483), range(910, 915)
med = statistics.median
nm = lambda x, ph, L, s: f"x{round(x * 100):03d}_h{round(ph * 1000):03d}_{L}_seed{s}"
trait = lambda k: (lambda x: x["t448"][k][0] if k == "drift" else x["t448"][k])
TRAITS = [("edge", "Edge MI", "{:+.3f}"), ("R", "R", "{:.3f}"), ("reset", "Reset", "{:.2f}"), ("wordmi", "Word MI", "{:+.3f}"),
          ("near", "Near", "{:+.1%}"), ("oneedit", "One-edit", "{:.1%}"), ("halves", "Halves", "{:+.3f}"), ("drift", "Drift rho", "{:+.2f}"),
          ("types", "Types", "{:,.0f}"), ("MF", "End lock", "{:+.3f}"), ("CV", "Length CV", "{:+.3f}"), ("Rlast", "R last", "{:+.3f}")]
EDGE, SINGLE, TYPES = lambda x: x["gates"]["edge"], lambda x: x["gates"]["single"], trait("types")
SPLIT = lambda x: x["split"]
MAIN = [("Edge excess", EDGE, "{:+.3f}"), ("Edge MI", trait("edge"), "{:+.3f}"), ("R", trait("R"), "{:.3f}"),
        ("Types per 10k", TYPES, "{:,.0f}"), ("Singletons", SINGLE, "{:.1%}"), ("Length CV", trait("CV"), "{:.3f}"),
        ("Mean length", lambda x: x["mean_len"], "{:.2f}"), ("Split share", SPLIT, "{:.1%}"),
        ("h2 chars", lambda x: x["gates"]["h2c"], "{:.3f}"), ("h2 glyphs", lambda x: x["gates"]["h2g"], "{:.3f}"),
        ("Near excess", lambda x: x["near"], "{:+.1%}")]
for L in "AB":
    words = T448.SC.words(T448.SC.structure(L))
    voy[L]["mean_len"] = sum(map(len, words)) / len(words)
misses = lambda x, L: T448.misses(x["t448"], voy[L]["t448"])
half = lambda x, k: x["pen"]["half_units"].get(k, 0) / sum(x["pen"]["half_units"].values())

groups = [(f"B x {x:g} p_h {p:g}, fit", "B", [G[nm(x, p, "B", s)] for s in FIT]) for x in XS for p in DOSES]
groups += [(f"{L} x {X:g} p_h {PH:g}, verdict", L, [VER[nm(X, PH, L, s)] for s in SEEDS]) for L in "BA"]

V80, V9, V72 = load(RES / "t580/verdict.json"), load(RES / "t579/verdict.json"), load(RES / "t572/verdict.json")
S80 = {L: [V80[f"x025_h050_{L}_seed{s}"] for s in range(900, 905)] for L in "BA"}
S9 = {L: [V9[f"k2_h050_{L}_seed{s}"] for s in range(890, 895)] for L in "BA"}
S72 = {L: [V72[f"h100_{L}_seed{s}"] for s in range(850, 855)] for L in "BA"}
ref = [(f"T580 {L} x 0.25 p_h 0.05, verdict", L, S80[L]) for L in "BA"]
ref += [(f"T579 {L} cap 2 p_h 0.05, verdict", L, S9[L]) for L in "BA"]
ref += [(f"T572 {L} no cap p_h 0.1, verdict", L, S72[L]) for L in "BA"]


def row(label, L, xs):
    cells = [f.format(med(map(g, xs))) if n != "Mean length" or all("mean_len" in x for x in xs) else "-" for n, g, f in MAIN]
    return f"| {label} | " + " | ".join(cells) + f" | {med(len(misses(x, L)) for x in xs):g} | {min(x['recovered'] for x in xs):.2%} |"


md = ["## T581: run on more often, lift inside entries less", "",
      "T580's scribe (four tables, p_f .85, p_o .3, p_h inside an entry, no run-together words). A written word stops at two",
      "half-units; with chance x its limit is raised to three. Plan: `plan.md`. Controls: `controls.md`.",
      "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.",
      "Medians over seeds (B fit 480-482, verdict 910-914); the reader is the lowest. Mean length is in glyphs per written word.", "",
      f"Verdict: **{T['verdict']}**; x {X:g}, p_h {PH:g} (tier: {T['tier']}).", "",
      "### Choice of cell (B fit)", "",
      "| x | p_h | Types off | Singletons off | Edge off | Split off | Misses | Reader | Eligible (edge 20%, split 15%, singletons 15%) | All four within 25% |",
      "|---:|---:|---:|---:|---:|---:|---:|---:|---|---|"]
md += [f"| {c['x']:g} | {c['ph']:g} | {c['off_types']:.1%} | {c['off_singletons']:.1%} | {c['off_edge']:.1%} | {c['off_split']:.1%} | "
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

md += ["", "### Verdict checks (seeds 910-914)", "",
       "| Section | Edge in band | R in band | Types | Singletons | Split share | Median misses | Held |", "|---|---:|---:|---:|---:|---:|---:|---|"]
for L in "BA":
    c = T["medians"][L]
    md.append(f"| {L} | {c['edge_trait']}/5 | {c['R_trait']}/5 | {c['types']:,.0f} ({c['types'] / voy[L]['t448']['types'] - 1:+.1%}) | "
              f"{c['singletons']:.1%} ({c['singletons'] / SINGLE(voy[L]) - 1:+.1%}) | "
              f"{c['split']:.1%} ({c['split'] / voy[L]['split'] - 1:+.1%}) | {c['misses']:g} | "
              f"{', '.join(k for k, v in c['holds'].items() if v) or 'none'} |")
tail = out / "reading.md"
if tail.exists(): md += ["", tail.read_text().rstrip()]
(out / "t581.md").write_text("\n".join(md) + "\n")
print("\n".join(md))

m = lambda g, xs: med(map(g, xs))
S81 = {L: [VER[nm(X, PH, L, s)] for s in SEEDS] for L in "BA"}
SHAPE = {"B": "circle", "A": "square"}
C72, C79, C80, FITC, NEW, VOY = dg.SERIES[-1], dg.SERIES[1], dg.SERIES[3], dg.SERIES[4], dg.SERIES[0], dg.SERIES[2]
pts = [(f"{n} verdict {L}", c, SHAPE[L], m(SPLIT, xs[L]), m(SINGLE, xs[L]))
       for n, c, xs in (("T572", C72, S72), ("T579", C79, S9), ("T580", C80, S80), ("T581", NEW, S81)) for L in "BA"]
grid = [(f"T581 fit B x {x:g} p_h {p:g}", FITC, "circle", m(SPLIT, [G[nm(x, p, "B", s)] for s in FIT]),
         m(SINGLE, [G[nm(x, p, "B", s)] for s in FIT])) for x in XS for p in DOSES]
pts += grid + [(f"Voynich {L}", VOY, SHAPE[L], SPLIT(voy[L]), SINGLE(voy[L])) for L in "BA"]
svg = dg.Svg(860)
dg.caption(svg, 16, 24, "One-off words against split share",
           "Medians over seeds. Closer to the Voynich of the same shape is better.")
dg.legend(svg, 844, 62, [("T572", C72), ("T579", C79), ("T580", C80), ("T581 fit", FITC), ("T581", NEW), ("Voynich", VOY)])
svg.text(16, 82, "circle: section B; square: section A (held out); T581 fit is the B grid on seeds 480-482", size=11, fill=dg.INK_SOFT)
x0, y0, w, h = 70, 100, 760, 380
xl = (min(p[3] for p in pts) - .02, max(p[3] for p in pts) + .02)
yl = (min(p[4] for p in pts) - .03, max(p[4] for p in pts) + .03)
PX, PY = dg.axes(svg, x0, y0, w, h, xl, yl, "split share (%)", "singletons (% of types)",
                 xfmt=lambda v: f"{v:.0%}", yfmt=lambda v: f"{v:.0%}")
for n, c, shape, a, b in pts:
    dg.marker(svg, shape, PX(a), PY(b), c, f"{n}: split {a:.1%}, singletons {b:.1%}")
for L, dx, dy in (("B", 26, 22), ("A", -30, -24)):
    dg.callout(svg, PX(SPLIT(voy[L])), PY(SINGLE(voy[L])), f"Voynich {L}", dx=dx, dy=dy)
dg.callout(svg, PX(m(SPLIT, S81["B"])), PY(m(SINGLE, S81["B"])), "T581 B", dx=26, dy=26)
height = dg.footnote(svg, ["scripts/t581_runon_less_lift.py on T580, T579 and T572", "Latin Bible, first 56,000 letters"],
                     dg.host_specs(), ["not a blind design: every habit was known"], 530, "github.com/nmoinvaz/voynich-log")
(out / "t581.svg").write_text(svg.finish(height))
