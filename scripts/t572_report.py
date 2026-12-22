"""T572 tables and graph. Usage: t572_report.py results/t572 REPO BIBLES DL"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402

out = Path(sys.argv[1]); RES = out.parent
load = lambda p: json.loads(p.read_text())
T = load(out / "t572.json"); voy = T["voynich"]
G, AG, VER = load(out / "grid.json"), load(out / "agrid.json"), load(out / "verdict.json")
T535 = load(RES / "t535/t535.json")["runs"]
T565 = load(RES / "t565/verdict.json")
T563 = load(RES / "t563/t563.json")["runs"]
argv, sys.argv = sys.argv, ["", sys.argv[2], sys.argv[3], ".", sys.argv[4]]
import t448_abbreviated_latin as T448  # noqa: E402
sys.argv = argv

DOSES, FIT, SEEDS = (0.0, .025, .05, .1), range(480, 483), range(850, 855)
med = statistics.median
nm = lambda ph, L, s: f"h{round(ph * 1000):03d}_{L}_seed{s}"
TRAITS = [("edge", "Edge MI", "{:+.3f}"), ("R", "R", "{:.3f}"), ("reset", "Reset", "{:.2f}"), ("wordmi", "Word MI", "{:+.3f}"),
          ("near", "Near", "{:+.1%}"), ("oneedit", "One-edit", "{:.1%}"), ("halves", "Halves", "{:+.3f}"), ("drift", "Drift rho", "{:+.2f}"),
          ("types", "Types", "{:,.0f}"), ("MF", "End lock", "{:+.3f}"), ("CV", "Length CV", "{:+.3f}"), ("Rlast", "R last", "{:+.3f}")]
MAIN = [("Edge excess", lambda x: x["gates"]["edge"], "{:+.3f}"), ("Edge MI", lambda x: x["t448"]["edge"], "{:+.3f}"),
        ("R", lambda x: x["t448"]["R"], "{:.3f}"), ("Types per 10k", lambda x: x["t448"]["types"], "{:,.0f}"),
        ("Singletons", lambda x: x["gates"]["single"], "{:.1%}"), ("Split share", lambda x: x["split"], "{:.1%}"),
        ("h2 chars", lambda x: x["gates"]["h2c"], "{:.3f}"), ("h2 glyphs", lambda x: x["gates"]["h2g"], "{:.3f}"),
        ("Near excess", lambda x: x["near"], "{:+.1%}")]
trait = lambda k: (lambda x: x["t448"][k][0] if k == "drift" else x["t448"][k])

groups = []  # (label, section, texts)
for L in "BA":
    groups += [(f"{L} p_h {ph}, fit" if L == "B" else f"{L} p_h {ph}, descriptive", L, [(G if L == "B" else AG)[nm(ph, L, s)] for s in FIT])
               for ph in DOSES]
    groups.append((f"{L} p_h {T['chosen']}, verdict", L, [VER[nm(T['chosen'], L, s)] for s in SEEDS]))
misses = lambda x, L: T448.misses(x["t448"], voy[L]["t448"])

md = ["## T572: fewer tables with the inner pen lift", "",
      "T565's four tables with T557's between-arm lift (p_f .85, p_o .3, inside an entry p_h). Plan: `plan.md`. Controls: `controls.md`.",
      "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.",
      "Medians over seeds (B fit and A descriptive 480-482, verdict 850-854); the reader is the lowest.", "",
      f"Verdict: **{T['verdict']}**; p_h {T['chosen']} (tier: {T['tier']}).", "",
      "### Choice of p_h (B fit)", "",
      "| p_h | Edge excess | Off Voynich | Split share | Off Voynich | Misses | Reader | Eligible (20% / 15%) | Both within 25% |",
      "|---:|---:|---:|---:|---:|---:|---:|---|---|"]
for ph, c in T["cells"].items():
    md.append(f"| {ph} | {c['edge']:+.3f} | {c['off_edge']:.1%} | {c['split']:.1%} | {c['off_split']:.1%} | {c['misses']:g} | {c['reader']:.2%} | "
              f"{'yes' if c['eligible'] else 'no'} | {'yes' if c['near'] else 'no'} |")
md += ["", "### Measures", "", "| Text | " + " | ".join(m[0] for m in MAIN) + " | Misses | Reader |", "|---|" + "---:|" * (len(MAIN) + 2)]
for L in "BA":
    md.append(f"| Voynich {L} | " + " | ".join(f.format(g(voy[L])) for _, g, f in MAIN) + " | - | - |")
for label, L, xs in groups:
    md.append(f"| {label} | " + " | ".join(f.format(med(map(g, xs))) for _, g, f in MAIN)
              + f" | {med(len(misses(x, L)) for x in xs):g} | {min(x['recovered'] for x in xs):.2%} |")
md += ["", "### The 12 T448 traits", "", "| Text | " + " | ".join(t[1] for t in TRAITS) + " |", "|---|" + "---:|" * len(TRAITS)]
for L in "BA":
    md.append(f"| Voynich {L} | " + " | ".join(f.format(trait(k)(voy[L])) for k, _, f in TRAITS) + " |")
for label, _, xs in groups:
    md.append(f"| {label} | " + " | ".join(f.format(med(map(trait(k), xs))) for k, _, f in TRAITS) + " |")
md += ["", "### Traits missed, per seed", "", "| Text | Per seed |", "|---|---|"]
md += [f"| {label} | " + "; ".join(", ".join(misses(x, L)) or "none" for x in xs) + " |" for label, L, xs in groups]
m = T["medians"]
md += ["", "### Verdict checks (seeds 850-854)", "", "| Section | Edge in band | R in band | Types | Split share | Median misses | Held |",
       "|---|---:|---:|---:|---:|---:|---|"]
for L in "BA":
    c = m[L]
    md.append(f"| {L} | {c['edge_trait']}/5 | {c['R_trait']}/5 | {c['types']:,.0f} ({c['types'] / voy[L]['t448']['types'] - 1:+.1%}) | "
              f"{c['split']:.1%} ({c['split'] / voy[L]['split'] - 1:+.1%}) | {c['misses']:g} | {', '.join(k for k, v in c['holds'].items() if v) or 'none'} |")
md += ["", "## Verdict", "",
       "**undecided**: not refuted, since p_h .05 and .1 bring B edge excess and split share within 25% together; not favored, since "
       "B types are 51.5% high and B misses 2 traits, and on A the edge and R traits are out of band on every seed.",
       "", "## Reading (exploratory, decides nothing)", "",
       "- On B at p_h .1, edge excess (+.248 against +.250) and split share (37.5% against 41.2%) are reached at once.",
       "- The p_h chosen on B overshoots on A: edge excess +.212 against +.138.",
       "- With the lift, four tables give 3,473 types per 10k at p_h .1; six tables gave 3,744 in T563. T565's run-together "
       "spacing gave 2,699. The lift text lacks that spacing.",
       "- Length CV (.56 against .35) misses on every verdict seed, and singletons are 77.6% against 67.9%."]
(out / "t572.md").write_text("\n".join(md) + "\n")
print("\n".join(md))

T5, GREY, T3, T7, V = dg.SERIES[3], dg.SERIES[-1], dg.SERIES[0], dg.SERIES[1], dg.SERIES[2]
svg = dg.Svg(960)
dg.caption(svg, 16, 24, "Edge coupling against split share: four tables, the pen lift, and both",
           "Medians of seeds. Closer to the Voynich is better; box: within 25% on both. Lines join rising p_h.")
dg.legend(svg, 944, 62, [("T535, six tables", GREY), ("T565, four tables", T5), ("T563, lift", T3), ("T572, four tables + lift", T7), ("Voynich", V)])
split, edge = (lambda x: x["split"]), (lambda x: x["gates"]["edge"])
point = lambda xs: (med(map(split, xs)), med(map(edge, xs)))
data = {}
for L in "BA":
    data[L] = {"t535": point([T535[f"full|{L}|{s}"] for s in range(610, 615)]),
               "t565": point([T565[f"{L}_k4_seed{s}"] for s in range(800, 805)]),
               "t563": [(ph, point([T563[f"{L}|{ph}|{s}"] for s in range(780, 785)])) for ph in (0.0, .05, .1, .2)],
               "t572": [(ph, point([(G if L == "B" else AG)[nm(ph, L, s)] for s in FIT])) for ph in DOSES],
               "ver": point([VER[nm(T['chosen'], L, s)] for s in SEEDS]), "voy": (voy[L]["split"], edge(voy[L]))}
for i, L in enumerate("BA"):
    d = data[L]
    x, y, w, h = 70 + i * 470, 112, 370, 330
    pts = [d["t535"], d["t565"], d["ver"], d["voy"], *(p for _, p in d["t563"] + d["t572"])]
    xs, ys = [p[0] for p in pts] + [d["voy"][0] * .75, d["voy"][0] * 1.25], [p[1] for p in pts] + [d["voy"][1] * .75, d["voy"][1] * 1.25]
    svg.text(x, y - 12, f"Section {L}" + (" (fit)" if L == "B" else " (held out)"), size=12, fill=dg.INK)
    X, Y = dg.axes(svg, x, y, w, h, (0, max(xs) * 1.08), (0, max(ys) * 1.08), "split share of one-off words", "edge excess (bits)",
                   xfmt=lambda v: f"{v:.0%}", yfmt=lambda v: f"{v:.2f}")
    vx_, vy = d["voy"]
    svg.add(f'<rect x="{X(vx_ * .75):.1f}" y="{Y(vy * 1.25):.1f}" width="{X(vx_ * 1.25) - X(vx_ * .75):.1f}" '
            f'height="{Y(vy * .75) - Y(vy * 1.25):.1f}" fill="none" stroke="{V}" stroke-width="1.5" stroke-dasharray="5 4"/>')
    for key, color in (("t563", T3), ("t572", T7)):
        line = d[key]
        for (_, a), (_, b) in zip(line, line[1:]): svg.line(X(a[0]), Y(a[1]), X(b[0]), Y(b[1]), color, 2)
        for ph, p in line: dg.marker(svg, "circle", X(p[0]), Y(p[1]), color, f"{key} {L} p_h {ph}: split {p[0]:.1%}, edge {p[1]:+.3f}")
        for ph, p in (line[0], line[-1]): svg.text(X(p[0]) + (-26 if key == "t572" and ph else 8), Y(p[1]) + (0 if key == "t572" and ph else 12), f"{ph:g}", size=10, fill=dg.INK)
    for key, color, shape in (("t535", GREY, "diamond"), ("t565", T5, "triangle"), ("ver", T7, "square"), ("voy", V, "diamond")):
        p = d[key]
        dg.marker(svg, shape, X(p[0]), Y(p[1]), color, f"{key} {L}: split {p[0]:.1%}, edge {p[1]:+.3f}")
    dg.callout(svg, X(vx_), Y(vy), f"Voynich {L}", dx=26, dy=-34 if L == "B" else 34)
    dg.callout(svg, X(d["ver"][0]), Y(d["ver"][1]), f"verdict seeds, p_h {T['chosen']:g}", dx=20 if L == "B" else -150, dy=36 if L == "B" else -30)
svg.text(16, 488, "square: T572 verdict seeds 850-854; circles: medians per p_h (T563 seeds 780-784, T572 seeds 480-482)", size=11, fill=dg.INK_SOFT)
height = dg.footnote(svg, ["scripts/t572_tables_lift.py on T565 and T557", "Latin Bible, first 56,000 letters"], dg.host_specs(),
                     ["not a blind design: both levers were known"], 500, "github.com/nmoinvaz/voynich-log")
(out / "t572.svg").write_text(svg.finish(height))
