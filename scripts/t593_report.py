"""T593 tables and graph. Usage: python3 -I -B t593_report.py results/t593"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402

out = Path(sys.argv[1]).resolve()
load = lambda p: json.loads(p.read_text())
T, FITR = load(out / "t593.json"), load(out / "fit_runs.json")
VERR = load(out / "verdict_runs.json") if (out / "verdict_runs.json").exists() else {}
voy, med = T["voynich"], statistics.median
QS, FIT, FIVE, SEEDS = (.5, .4, .3, .2, .1), range(480, 483), range(480, 485), range(970, 975)
key = lambda q, L, s: f"q{round(q * 100):03d}_{L}_seed{s}"
verdict = "refuted" if T["refuted"] else T["verdict"]

trait = lambda k: (lambda x: x["t448"][k][0] if k == "drift" else x["t448"][k])
MAIN = [("Edge excess", lambda x: x["gates"]["edge"], "{:+.3f}"), ("Edge MI", trait("edge"), "{:+.3f}"), ("R", trait("R"), "{:.3f}"),
        ("Types per 10k", trait("types"), "{:,.0f}"), ("Singletons", lambda x: x["gates"]["single"], "{:.1%}"),
        ("Length CV", trait("CV"), "{:.3f}"), ("Split share", lambda x: x["split"], "{:.1%}"),
        ("h2 chars", lambda x: x["gates"]["h2c"], "{:.3f}"), ("h2 glyphs", lambda x: x["gates"]["h2g"], "{:.3f}"),
        ("Near excess", lambda x: x["near"], "{:+.1%}")]
TRAITS = [("edge", "Edge MI", "{:+.3f}"), ("R", "R", "{:.3f}"), ("reset", "Reset", "{:.2f}"), ("wordmi", "Word MI", "{:+.3f}"),
          ("near", "Near", "{:+.1%}"), ("oneedit", "One-edit", "{:.1%}"), ("halves", "Halves", "{:+.3f}"),
          ("drift", "Drift rho", "{:+.2f}"), ("types", "Types", "{:,.0f}"), ("MF", "End lock", "{:+.3f}"),
          ("CV", "Length CV", "{:+.3f}"), ("Rlast", "R last", "{:+.3f}")]

# (label, texts)
groups = [(f"A q {q:.2f}, fit 480-482", [FITR[key(q, "A", s)] for s in FIT]) for q in QS]
groups.append(("A q 0.10, seeds 480-484 (refutation test)", [FITR[key(.1, "A", s)] for s in FIVE]))
if VERR:
    groups += [(f"{L} q {q:.2f}, verdict 970-974", [VERR[key(T['chosen'], L, s)] for s in SEEDS])
               for L, q in (("A", T["chosen"]), ("B", .7))]
groups = [(n, [x for x in xs if "undecodable" not in x]) for n, xs in groups]


def table(cols, rows):
    return ["| " + " | ".join(cols) + " |", "|---|" + "---:|" * (len(cols) - 1)] + ["| " + " | ".join(r) + " |" for r in rows]


md = ["## T593: section A's scribe follows the chart less often", "",
      "T581's scribe at x .5, p_h .025; A's chart share q lowered, B at q .70. Plan: `plan.md`. Controls: `controls.md`.",
      "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.",
      "Medians over seeds; the reader is the lowest.", "", f"Verdict: **{verdict}**.", "",
      "q is set in `t489_fusion.Q` (line 12), read by the scribe (`t489_fusion.py` line 52) and by the reader",
      "(`t546_final_pen_lift.py` line 133).", "",
      "### Choice of q (fit seeds 480-482, section A)", ""]
md += table(["q", "Edge off", "Singletons off", "Median misses", "Edge in band", "R in band", "Eligible"],
            [[f"{float(q):.2f}", f"{c['off_edge']:.1%}", f"{c['off_singletons']:.1%}", f"{c['misses']:g}", f"{c['edge_in']}/{c['n']}",
              f"{c['R_in']}/{c['n']}", "yes" if c["eligible"] else "no"] for q, c in T["cells"].items()])
stop = " The run stops after the fit stage: no verdict seeds, and B is not generated." if T["refuted"] else ""
md += ["", (f"Chosen q: {T['chosen']:.2f}." if T["eligible"] else "No cell is eligible.") + stop,
       f"At q .10 the T448 edge trait is above band on {len(T['q010_above'])}/5 fit seeds (refutes at 4).", "",
       "### Measures", ""]
md += table(["Text", *(m[0] for m in MAIN), "Edge in band", "R in band", "Median misses", "Reader"],
            [[f"Voynich {L}", *(f.format(g(voy[L])) for _, g, f in MAIN), "-", "-", "-", "-"] for L in "AB"]
            + [[n, *(f.format(med(map(g, xs))) for _, g, f in MAIN), f"{sum('edge' not in x['misses'] for x in xs)}/{len(xs)}",
                f"{sum('R' not in x['misses'] for x in xs)}/{len(xs)}", f"{med(len(x['misses']) for x in xs):g}",
                f"{min(x['recovered'] for x in xs):.2%}"] for n, xs in groups])
md += ["", "### The 12 T448 traits", ""]
md += table(["Text", *(t[1] for t in TRAITS)],
            [[f"Voynich {L}", *(f.format(trait(k)(voy[L])) for k, _, f in TRAITS)] for L in "AB"]
            + [[n, *(f.format(med(map(trait(k), xs))) for k, _, f in TRAITS)] for n, xs in groups])
md += ["", "### Traits missed, per seed", ""]
md += table(["Text", "Per seed"], [[n, "; ".join(", ".join(x["misses"]) or "none" for x in xs)] for n, xs in groups])
if VERR:
    md += ["", "### Verdict checks", ""]
    md += table(["Check", "Held"], [[k, "yes" if v else "no"] for k, v in T["holds"].items()])
if (out / "reading.md").exists(): md += ["", (out / "reading.md").read_text().rstrip()]
(out / "t593.md").write_text("\n".join(md) + "\n")
print("\n".join(md))

T["misses"] = {n: x.get("misses") for n, x in sorted({**{f"fit_{k}": v for k, v in FITR.items()},
                                                      **{f"verdict_{k}": v for k, v in VERR.items()}}.items())}
(out / "t593.json").write_text(json.dumps(T, indent=1) + "\n")

edge = lambda x: x["gates"]["edge"]
target = voy["A"]["gates"]["edge"]
pts = [edge(x) for k, x in {**FITR, **{k: v for k, v in VERR.items() if "_A_" in k}}.items() if "undecodable" not in x]
lo, hi = min(pts + [target * .8]) - .01, max(pts + [target * 1.2]) + .01
svg = dg.Svg(860)
dg.caption(svg, 16, 24, "Section A's coupling against the share of junctions that follow the chart",
           "Edge excess, bits. Dots: each seed. Line: median of seeds 480-482. Band: Voynich A plus or minus 20%; closer is better.")
series = [("fit seeds", dg.SERIES[0])] + ([("verdict seeds", dg.SERIES[1])] if VERR else []) + [("Voynich A", dg.SERIES[2])]
dg.legend(svg, 844, 66, series)
x0, y0, w, h = 70, 90, 750, 340
PX, PY = dg.axes(svg, x0, y0, w, h, (.05, .55), (lo, hi), "chart share q", "edge excess (bits)",
                 xfmt=lambda v: f"{v:.2f}", yfmt=lambda v: f"{v:+.2f}")
svg.add(f'<rect x="{x0}" y="{PY(target * 1.2):.1f}" width="{w}" height="{PY(target * .8) - PY(target * 1.2):.1f}" '
        f'fill="{dg.SERIES[2]}" opacity="0.16"/>')
svg.line(x0, PY(target), x0 + w, PY(target), dg.SERIES[2], 2)
meds = {q: med(edge(FITR[key(q, "A", s)]) for s in FIT if "undecodable" not in FITR[key(q, "A", s)]) for q in QS}
for a, b in zip(QS, QS[1:]):
    svg.line(PX(a), PY(meds[a]), PX(b), PY(meds[b]), dg.SERIES[0], 2)
for q in QS:
    for s in (FIVE if q == .1 else FIT):
        x = FITR[key(q, "A", s)]
        if "undecodable" not in x:
            dg.marker(svg, "circle", PX(q), PY(edge(x)), dg.SERIES[0], f"q {q:.2f}, seed {s}: {edge(x):+.3f}")
if VERR:
    for s in SEEDS:
        x = VERR[key(T["chosen"], "A", s)]
        if "undecodable" not in x:
            dg.marker(svg, "square", PX(T["chosen"]) + 12, PY(edge(x)), dg.SERIES[1], f"verdict seed {s}: {edge(x):+.3f}")
dg.callout(svg, PX(.5), PY(meds[.5]), f"q .50 as is: {meds[.5]:+.3f}", dx=-110, dy=-22)
dg.callout(svg, PX(.1), PY(meds[.1]), f"q .10: {meds[.1]:+.3f}", dx=30, dy=-28)
height = dg.footnote(svg, ["scripts/t593_a_chart_less.py on t581_runon_less_lift.py", "Latin Bible, first 56,000 letters"],
                     dg.host_specs(), ["not a blind design: A's high coupling was already known"], 490,
                     "github.com/nmoinvaz/voynich-log")
(out / "t593.svg").write_text(svg.finish(height))
