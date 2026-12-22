"""T579 tables and graph. Usage: t579_report.py results/t579 REPO BIBLES DL"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402

out = Path(sys.argv[1]).resolve(); RES = out.parent
load = lambda p: json.loads(p.read_text())
T = load(out / "t579.json"); voy = T["voynich"]; CAP, PH = T["chosen"]["cap"], T["chosen"]["ph"]
G, VER = load(out / "grid.json"), load(out / "verdict.json")
T535 = load(RES / "t535/t535.json")["runs"]
T565, T572, T578 = (load(RES / f"{n}/verdict.json") for n in ("t565", "t572", "t578"))
PH578 = load(RES / "t578/t578.json")["chosen"]
repo = sys.argv[2]
argv, sys.argv = sys.argv, ["", repo, sys.argv[3], ".", sys.argv[4]]
import t448_abbreviated_latin as T448  # noqa: E402
T448.mx.setup(repo, sys.argv[4])
sys.argv = argv

CAPS, DOSES, FIT, SEEDS = (2, 3), (.05, .1, .2), range(480, 483), range(890, 895)
med = statistics.median
nm = lambda cap, ph, L, s: f"k{cap}_h{round(ph * 1000):03d}_{L}_seed{s}"
lift = lambda ph, L, s: f"h{round(ph * 1000):03d}_{L}_seed{s}"


def mean_len(words): return sum(map(len, words)) / len(words)


def text_len(name):
    lines = (RES / f"{name}.lines.jsonl").read_text().splitlines()
    return mean_len([w for ln in lines for w in json.loads(ln)])


trait = lambda k: (lambda x: x["t448"][k][0] if k == "drift" else x["t448"][k])
TRAITS = [("edge", "Edge MI", "{:+.3f}"), ("R", "R", "{:.3f}"), ("reset", "Reset", "{:.2f}"), ("wordmi", "Word MI", "{:+.3f}"),
          ("near", "Near", "{:+.1%}"), ("oneedit", "One-edit", "{:.1%}"), ("halves", "Halves", "{:+.3f}"), ("drift", "Drift rho", "{:+.2f}"),
          ("types", "Types", "{:,.0f}"), ("MF", "End lock", "{:+.3f}"), ("CV", "Length CV", "{:+.3f}"), ("Rlast", "R last", "{:+.3f}")]
MAIN = [("Edge excess", lambda x: x["gates"]["edge"], "{:+.3f}"), ("Edge MI", trait("edge"), "{:+.3f}"), ("R", trait("R"), "{:.3f}"),
        ("Types per 10k", trait("types"), "{:,.0f}"), ("Singletons", lambda x: x["gates"]["single"], "{:.1%}"),
        ("Length CV", trait("CV"), "{:.3f}"), ("Mean length", lambda x: x["mean_len"], "{:.2f}"),
        ("Split share", lambda x: x["split"], "{:.1%}"), ("h2 chars", lambda x: x["gates"]["h2c"], "{:.3f}"),
        ("h2 glyphs", lambda x: x["gates"]["h2g"], "{:.3f}"), ("Near excess", lambda x: x["near"], "{:+.1%}")]
for L in "AB": voy[L]["mean_len"] = mean_len(T448.SC.words(T448.SC.structure(L)))
misses = lambda x, L: T448.misses(x["t448"], voy[L]["t448"])

groups = [(f"B cap {c} p_h {p}, fit", "B", [G[nm(c, p, "B", s)] for s in FIT]) for c in CAPS for p in DOSES]
groups += [(f"{L} cap {CAP} p_h {PH}, verdict", L, [VER[nm(CAP, PH, L, s)] for s in SEEDS]) for L in "BA"]

md = ["## T579: four tables and the inner lift, with a cap on how far the pen runs", "",
      "T572's scribe (four tables, p_f .85, p_o .3, p_h inside an entry, no run-together words) with T547's cap on half-word",
      "units per written word (prefix or suffix 1, whole word 2). Plan: `plan.md`. Controls: `controls.md`.",
      "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.",
      "Medians over seeds (B fit 480-482, verdict 890-894); the reader is the lowest. Mean length is in glyphs per written word.", "",
      f"Verdict: **{T['verdict']}**; cap {CAP}, p_h {PH} (tier: {T['tier']}).", "",
      "### Choice of cell (B fit)", "",
      "| Cap | p_h | Types off | Edge off | Split off | Misses | Reader | Eligible (edge 20%, split 15%) | All three within 25% |",
      "|---:|---:|---:|---:|---:|---:|---:|---|---|"]
md += [f"| {c['cap']} | {c['ph']} | {c['off_types']:.1%} | {c['off_edge']:.1%} | {c['off_split']:.1%} | {c['misses']:g} | {c['reader']:.2%} | "
       f"{'yes' if c['eligible'] else 'no'} | {'yes' if c['near'] else 'no'} |" for c in T["cells"].values()]
md += ["", "### Measures", "", "| Text | " + " | ".join(m[0] for m in MAIN) + " | Misses | Reader |", "|---|" + "---:|" * (len(MAIN) + 2)]
md += [f"| Voynich {L} | " + " | ".join(f.format(g(voy[L])) for _, g, f in MAIN) + " | - | - |" for L in "BA"]
md += [f"| {label} | " + " | ".join(f.format(med(map(g, xs))) for _, g, f in MAIN)
       + f" | {med(len(misses(x, L)) for x in xs):g} | {min(x['recovered'] for x in xs):.2%} |" for label, L, xs in groups]
md += ["", "### The 12 T448 traits", "", "| Text | " + " | ".join(t[1] for t in TRAITS) + " |", "|---|" + "---:|" * len(TRAITS)]
md += [f"| Voynich {L} | " + " | ".join(f.format(trait(k)(voy[L])) for k, _, f in TRAITS) + " |" for L in "BA"]
md += [f"| {label} | " + " | ".join(f.format(med(map(trait(k), xs))) for k, _, f in TRAITS) + " |" for label, _, xs in groups]
md += ["", "### Traits missed, per seed", "", "| Text | Per seed |", "|---|---|"]
md += [f"| {label} | " + "; ".join(", ".join(misses(x, L)) or "none" for x in xs) + " |" for label, L, xs in groups]

md += ["", "### Written words by half-units", "", "Share of written words, medians over seeds.", "",
       "| Text | 1 | 2 | 3 |", "|---|---:|---:|---:|"]
for label, _, xs in groups:
    share = lambda k: med(x["pen"]["half_units"].get(k, 0) / sum(x["pen"]["half_units"].values()) for x in xs)
    md.append(f"| {label} | " + " | ".join(f"{share(k):.1%}" for k in "123") + " |")

md += ["", "### Verdict checks (seeds 890-894)", "",
       "| Section | Edge in band | R in band | Types | Split share | Median misses | Held |", "|---|---:|---:|---:|---:|---:|---|"]
for L in "BA":
    c = T["medians"][L]
    md.append(f"| {L} | {c['edge_trait']}/5 | {c['R_trait']}/5 | {c['types']:,.0f} ({c['types'] / voy[L]['t448']['types'] - 1:+.1%}) | "
              f"{c['split']:.1%} ({c['split'] / voy[L]['split'] - 1:+.1%}) | {c['misses']:g} | "
              f"{', '.join(k for k, v in c['holds'].items() if v) or 'none'} |")

SRC = [("T535", "six tables, run-together", lambda L: [T535[f"full|{L}|{s}"] for s in range(610, 615)],
        lambda L: [f"t535/{L}_seed{s}" for s in range(610, 615)]),
       ("T565", "four tables, run-together", lambda L: [T565[f"{L}_k4_seed{s}"] for s in range(800, 805)],
        lambda L: [f"t565/{L}_seed{s}" for s in range(800, 805)]),
       ("T572", "four tables, lift", lambda L: [T572[lift(.1, L, s)] for s in range(850, 855)],
        lambda L: [f"t572/{L}_seed{s}" for s in range(850, 855)]),
       ("T578", "four tables, lift + run-together", lambda L: [T578[lift(PH578, L, s)] for s in range(880, 885)],
        lambda L: [f"t578/{L}_seed{s}" for s in range(880, 885)]),
       ("T579", f"four tables, lift, cap {CAP}", lambda L: [VER[nm(CAP, PH, L, s)] for s in SEEDS],
        lambda L: [f"t579/{L}_seed{s}" for s in SEEDS])]
GET = [lambda x: x["gates"]["edge"], trait("types"), lambda x: x["split"], trait("CV")]

md += ["", "### Against earlier scribes (verdict seeds, medians)", "",
       "| Scribe | Section | Edge excess | Types per 10k | Split share | Length CV | Mean length |", "|---|---|---:|---:|---:|---:|---:|"]
pts = {}
for n, what, xs, files in SRC:
    for L in "BA":
        pts[n, L] = [med(map(g, xs(L))) for g in GET]
        e, t, s, c = pts[n, L]
        md.append(f"| {n}, {what} | {L} | {e:+.3f} | {t:,.0f} | {s:.1%} | {c:.3f} | {med(map(text_len, files(L))):.2f} |")
for L in "BA":
    pts["Voynich", L] = [g(voy[L]) for g in GET]
    e, t, s, c = pts["Voynich", L]
    md.append(f"| Voynich | {L} | {e:+.3f} | {t:,.0f} | {s:.1%} | {c:.3f} | {voy[L]['mean_len']:.2f} |")
tail = out / "reading.md"
if tail.exists(): md += ["", tail.read_text().rstrip()]
(out / "t579.md").write_text("\n".join(md) + "\n")
print("\n".join(md))

COL = {"T535": dg.SERIES[-1], "T565": dg.SERIES[3], "T572": dg.SERIES[1], "T578": dg.SERIES[4], "T579": dg.SERIES[0], "Voynich": dg.SERIES[2]}
SHAPE = {"B": "circle", "A": "square"}
PANELS = [("Word types against edge coupling", "edge excess (bits)", "word types per 10k tokens (count)", 0, 1, "{:+.2f}", "{:,.0f}"),
          ("Word-length spread against split share", "split share of one-off words (%)", "word-length CV (sd / mean)", 2, 3,
           "{:.0%}", "{:.2f}")]
svg = dg.Svg(960)
dg.caption(svg, 16, 24, "Four tables and the pen lift, with and without a cap on the written word",
           "Medians of five verdict seeds. Closer to the Voynich of the same shape is better.")
dg.legend(svg, 944, 62, [*((f"{n} {w}" if n == "T579" else n, COL[n]) for n, w, _, _ in SRC), ("Voynich", COL["Voynich"])])
svg.text(16, 82, "circle: section B; square: section A (held out)", size=11, fill=dg.INK_SOFT)
for i, (title, xlab, ylab, jx, jy, fx, fy) in enumerate(PANELS):
    x, y, w, h = 70 + i * 470, 122, 370, 330
    lims = []
    for j in (jx, jy):
        vals = [p[j] for p in pts.values()]
        pad = (max(vals) - min(vals)) * .14
        lims.append((max(0, min(vals) - pad), max(vals) + pad))
    svg.text(x, y - 12, title, size=12, fill=dg.INK)
    X, Y = dg.axes(svg, x, y, w, h, lims[0], lims[1], xlab, ylab, xfmt=lambda v, f=fx: f.format(v), yfmt=lambda v, f=fy: f.format(v))
    for (n, L), p in pts.items():
        dg.marker(svg, SHAPE[L], X(p[jx]), Y(p[jy]), COL[n], f"{n}, {L}: {fx.format(p[jx])}, {fy.format(p[jy])}")
    for L in "BA":
        p = pts["Voynich", L]
        dg.callout(svg, X(p[jx]), Y(p[jy]), f"Voynich {L}", dx=18, dy=-20 if L == "B" else (-30 if i else 26))
    p = pts["T579", "B"]
    dg.callout(svg, X(p[jx]), Y(p[jy]), "T579 B", dx=-90 if i else -70, dy=-8 if i else -28)
height = dg.footnote(svg, ["scripts/t579_tables_lift_cap.py on T572 and T547", "Latin Bible, first 56,000 letters"], dg.host_specs(),
                     ["not a blind design: every habit was known"], 500, "github.com/nmoinvaz/voynich-log")
(out / "t579.svg").write_text(svg.finish(height))
