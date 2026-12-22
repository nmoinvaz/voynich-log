"""T578 tables and graph. Usage: t578_report.py results/t578 REPO BIBLES DL"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402

out = Path(sys.argv[1]).resolve(); RES = out.parent
load = lambda p: json.loads(p.read_text())
T = load(out / "t578.json"); voy = T["voynich"]; ph0 = T["chosen"]
G, AG, VER = load(out / "grid.json"), load(out / "agrid.json"), load(out / "verdict.json")
T535 = load(RES / "t535/t535.json")["runs"]
T565, T572 = load(RES / "t565/verdict.json"), load(RES / "t572/verdict.json")
argv, sys.argv = sys.argv, ["", sys.argv[2], sys.argv[3], ".", sys.argv[4]]
import t448_abbreviated_latin as T448  # noqa: E402
sys.argv = argv

DOSES, FIT, SEEDS = (.025, .05, .1), range(480, 483), range(880, 885)
med = statistics.median
nm = lambda ph, L, s: f"h{round(ph * 1000):03d}_{L}_seed{s}"
TRAITS = [("edge", "Edge MI", "{:+.3f}"), ("R", "R", "{:.3f}"), ("reset", "Reset", "{:.2f}"), ("wordmi", "Word MI", "{:+.3f}"),
          ("near", "Near", "{:+.1%}"), ("oneedit", "One-edit", "{:.1%}"), ("halves", "Halves", "{:+.3f}"), ("drift", "Drift rho", "{:+.2f}"),
          ("types", "Types", "{:,.0f}"), ("MF", "End lock", "{:+.3f}"), ("CV", "Length CV", "{:+.3f}"), ("Rlast", "R last", "{:+.3f}")]
MAIN = [("Edge excess", lambda x: x["gates"]["edge"], "{:+.3f}"), ("Edge MI", lambda x: x["t448"]["edge"], "{:+.3f}"),
        ("R", lambda x: x["t448"]["R"], "{:.3f}"), ("Types per 10k", lambda x: x["t448"]["types"], "{:,.0f}"),
        ("Singletons", lambda x: x["gates"]["single"], "{:.1%}"), ("Length CV", lambda x: x["t448"]["CV"], "{:.3f}"),
        ("Split share", lambda x: x["split"], "{:.1%}"), ("h2 chars", lambda x: x["gates"]["h2c"], "{:.3f}"),
        ("h2 glyphs", lambda x: x["gates"]["h2g"], "{:.3f}"), ("Near excess", lambda x: x["near"], "{:+.1%}")]
trait = lambda k: (lambda x: x["t448"][k][0] if k == "drift" else x["t448"][k])
misses = lambda x, L: T448.misses(x["t448"], voy[L]["t448"])

groups = []  # (label, section, texts)
for L in "BA":
    src, tag = (G, "fit") if L == "B" else (AG, "descriptive")
    groups += [(f"{L} p_h {ph}, {tag}", L, [src[nm(ph, L, s)] for s in FIT]) for ph in DOSES]
    groups.append((f"{L} p_h {ph0}, verdict", L, [VER[nm(ph0, L, s)] for s in SEEDS]))

print(f"Verdict: {T['verdict']}; p_h {ph0} (tier: {T['tier']})")
print("\n| p_h | Types off | Edge off | Split off | Misses | Reader | Eligible | Near |\n|---:|---:|---:|---:|---:|---:|---|---|")
for ph, c in T["cells"].items():
    print(f"| {ph} | {c['off_types']:.1%} | {c['off_edge']:.1%} | {c['off_split']:.1%} | {c['misses']:g} | {c['reader']:.2%} | "
          f"{'yes' if c['eligible'] else 'no'} | {'yes' if c['near'] else 'no'} |")
print("\n| Text | " + " | ".join(m[0] for m in MAIN) + " | Misses | Reader |")
print("|---|" + "---:|" * (len(MAIN) + 2))
for L in "BA":
    print(f"| Voynich {L} | " + " | ".join(f.format(g(voy[L])) for _, g, f in MAIN) + " | - | - |")
for label, L, xs in groups:
    print(f"| {label} | " + " | ".join(f.format(med(map(g, xs))) for _, g, f in MAIN)
          + f" | {med(len(misses(x, L)) for x in xs):g} | {min(x['recovered'] for x in xs):.2%} |")
print("\n| Text | " + " | ".join(t[1] for t in TRAITS) + " |\n|---|" + "---:|" * len(TRAITS))
for L in "BA":
    print(f"| Voynich {L} | " + " | ".join(f.format(trait(k)(voy[L])) for k, _, f in TRAITS) + " |")
for label, _, xs in groups:
    print(f"| {label} | " + " | ".join(f.format(med(map(trait(k), xs))) for k, _, f in TRAITS) + " |")
print("\n| Text | Traits missed, per seed |\n|---|---|")
for label, L, xs in groups:
    print(f"| {label} | " + "; ".join(", ".join(misses(x, L)) or "none" for x in xs) + " |")
print("\nVerdict seeds:", json.dumps(T["medians"]))

SRC = [("T535, six tables, run-together", lambda L: [T535[f"full|{L}|{s}"] for s in range(610, 615)]),
       ("T565, four tables, run-together", lambda L: [T565[f"{L}_k4_seed{s}"] for s in range(800, 805)]),
       ("T572, four tables, lift", lambda L: [T572[nm(.1, L, s)] for s in range(850, 855)]),
       ("T578, four tables, lift + run-together", lambda L: [VER[nm(ph0, L, s)] for s in SEEDS])]
COL = [dg.SERIES[-1], dg.SERIES[3], dg.SERIES[1], dg.SERIES[0]]
VC, SHAPE = dg.SERIES[2], {"B": "circle", "A": "square"}

PANELS = [("Word types against edge coupling", "edge excess (bits)", "word types per 10k tokens (count)",
           lambda x: x["gates"]["edge"], lambda x: x["t448"]["types"], "{:+.2f}", "{:,.0f}"),
          ("Word-length spread against split share", "split share of one-off words (%)", "word-length CV (sd / mean)",
           lambda x: x["split"], lambda x: x["t448"]["CV"], "{:.0%}", "{:.2f}")]
svg = dg.Svg(960)
dg.caption(svg, 16, 24, "Four tables with both spacing habits against each alone",
           "Medians of five verdict seeds. Closer to the Voynich of the same shape is better.")
dg.legend(svg, 944, 62, [*((n, c) for (n, _), c in zip(SRC, COL)), ("Voynich", VC)])
svg.text(16, 82, "circle: section B; square: section A (held out)", size=11, fill=dg.INK_SOFT)
for i, (title, xlab, ylab, gx, gy, fx, fy) in enumerate(PANELS):
    x, y, w, h = 70 + i * 470, 122, 370, 330
    pts = {(n, L): (med(map(gx, xs(L))), med(map(gy, xs(L)))) for n, xs in SRC for L in "BA"}
    ref = {L: (gx(voy[L]), gy(voy[L])) for L in "BA"}
    lims = []
    for j in (0, 1):
        vals = [p[j] for p in [*pts.values(), *ref.values()]]
        pad = (max(vals) - min(vals)) * .14
        lims.append((max(0, min(vals) - pad), max(vals) + pad))
    svg.text(x, y - 12, title, size=12, fill=dg.INK)
    X, Y = dg.axes(svg, x, y, w, h, lims[0], lims[1], xlab, ylab, xfmt=lambda v, f=fx: f.format(v), yfmt=lambda v, f=fy: f.format(v))
    for (n, _), color in zip(SRC, COL):
        for L in "BA":
            p = pts[n, L]
            dg.marker(svg, SHAPE[L], X(p[0]), Y(p[1]), color, f"{n}, {L}: {fx.format(p[0])}, {fy.format(p[1])}")
    for L in "BA":
        p = ref[L]
        dg.marker(svg, SHAPE[L], X(p[0]), Y(p[1]), VC, f"Voynich {L}: {fx.format(p[0])}, {fy.format(p[1])}")
        dg.callout(svg, X(p[0]), Y(p[1]), f"Voynich {L}", dx=18, dy=-20 if L == "B" else 26)
    p = pts[SRC[-1][0], "B"]
    dg.callout(svg, X(p[0]), Y(p[1]), "T578 B", dx=-70, dy=-28)
height = dg.footnote(svg, ["scripts/t578_tables_lift_joins.py on T572", "Latin Bible, first 56,000 letters"], dg.host_specs(),
                     ["not a blind design: both habits were known"], 500, "github.com/nmoinvaz/voynich-log")
(out / "t578.svg").write_text(svg.finish(height))
