"""T562 tables and graph from t562.json. Usage: t562_report.py REPO BIBLES WORK DL OUTDIR (results/t562)"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402
import scorecard as SC  # noqa: E402
import t448_abbreviated_latin as T448  # noqa: E402
from t562_inner_lift_dose import decide, spearman  # noqa: E402

out = Path(sys.argv[5]); R = json.load(open(out / "t562.json")); V = R["voynich"]
DOSES, SEEDS = (0.0, .05, .1, .2), range(770, 775)
run = lambda L, ph, s: R["runs"][f"{L}|{ph}|{s}"]
COLS = (("Edge (gates)", lambda y: y["gates"]["edge"], "{:+.3f}"), ("Edge (T448)", lambda y: y["t448"]["edge"], "{:+.3f}"),
        ("R", lambda y: y["t448"]["R"], "{:.3f}"), ("Split share", lambda y: y["split"], "{:.1%}"),
        ("Singletons", lambda y: y["gates"]["single"], "{:.1%}"), ("Types per 10k", lambda y: y["t448"]["types"], "{:,.0f}"),
        ("Word-length CV", lambda y: y["t448"]["CV"], "{:.3f}"), ("T448 missed", lambda y: len(y["misses"]), "{:g}"),
        ("Reader", lambda y: y["recovered"], "{:.2%}"))
head = lambda a, b: ["", f"| {a} | {b} | " + " | ".join(c[0] for c in COLS) + " |", "|---|---|" + "---:|" * len(COLS)]
voy = lambda L: f"| Voynich {L} | - | " + " | ".join("-" if n in ("T448 missed", "Reader") else fm.format(f(V[L]))
                                                    for n, f, fm in COLS) + " |"
rho = {L: {k: spearman([ph for ph in DOSES for _ in SEEDS], [f(run(L, ph, s)) for ph in DOSES for s in SEEDS])
           for k, f in (("edge", lambda y: y["gates"]["edge"]), ("R", lambda y: y["t448"]["R"]), ("split", lambda y: y["split"]),
                        ("edge_t448", lambda y: y["t448"]["edge"]))} for L in "BA"}
low = [(k, x["recovered"]) for k, x in R["runs"].items() if x["recovered"] < .99]
med = lambda L, ph, f: statistics.median(f(run(L, ph, s)) for s in SEEDS)

md = ["## T562: dose test of the lift between prefix and suffix halves", "",
      "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used. T557's arm between, "
      "p_f .85, p_o .3, inner lift p_h; seeds 770-774. Plan and rule: `plan.md`. Controls: `controls.md`.", "",
      f"Verdict: **{R['verdict']}**. The reader recovered under 99% of the letters on " +
      ", ".join(f"section {k.split('|')[0]}, p_h {k.split('|')[1]}, seed {k.split('|')[2]} ({v:.2%})" for k, v in low) +
      f"; the other {len(R['runs']) - len(low)} texts pass. The plan makes any such text a failed control, and seeds are not "
      "replaced, so the rule is not applied.", "",
      "Everything below was measured in the same run as the reader check. It is **exploratory** and decides nothing.", "",
      "### Spearman rho of p_h against each measure, 20 points per section (exploratory)", "",
      f"Had the control passed, the rule would read {decide(rho, 'edge')} (with T448's edge trait: {decide(rho, 'edge_t448')}).",
      "", "| Section | Edge (gates) | R | Split share | Edge (T448), not in the rule |", "|---|---:|---:|---:|---:|"]
for L in "BA":
    md.append(f"| {L} | " + " | ".join(f"{rho[L][k]:.3f}" for k in ("edge", "R", "split", "edge_t448")) + " |")
for L in "BA":
    md += ["", f"### Section {L}, medians over 5 seeds", *head("Text", "p_h"), voy(L)]
    for ph in DOSES:
        md.append(f"| median | {ph} | " + " | ".join(fm.format(med(L, ph, f)) for _, f, fm in COLS) + " |")
for L in "BA":
    md += ["", f"### Section {L}, change from p_h 0 to .2 within each seed", "",
           "| Seed | " + " | ".join(c[0] for c in COLS) + " |", "|---|" + "---:|" * len(COLS)]
    fmts = ("{:+.3f}", "{:+.3f}", "{:+.3f}", "{:+.1f} pts", "{:+.1f} pts", "{:+,.0f}", "{:+.3f}", "{:+g}", "{:+.2f} pts")
    scale = (1, 1, 1, 100, 100, 1, 1, 1, 100)
    for s in SEEDS:
        md.append(f"| {s} | " + " | ".join(fm.format(k * (f(run(L, .2, s)) - f(run(L, 0.0, s))))
                                           for (_, f, _), fm, k in zip(COLS, fmts, scale)) + " |")
for L in "BA":
    md += ["", f"### Section {L}, every text", *head("Seed", "p_h"), voy(L)]
    for s in SEEDS:
        for ph in DOSES:
            md.append(f"| {s} | {ph} | " + " | ".join(fm.format(f(run(L, ph, s))) for _, f, fm in COLS) + " |")
for L in "BA":
    md += ["", f"### T448 traits, section {L} (seeds matching the Voynich, of 5)", "",
           "| Trait | Voynich | " + " | ".join(f"p_h {p}: median | match" for p in DOSES) + " |",
           "|---|---:|" + "---:|" * 8]
    for k in T448.KEYS:
        cells = []
        for ph in DOSES:
            xs = [run(L, ph, s) for s in SEEDS]
            vals = [x["t448"][k] for x in xs]
            v = statistics.median(vals)
            cells.append(f"{SC.fmt(k, v) if k != 'drift' else f'{v[0]:+.2f}'} | {sum(k not in x['misses'] for x in xs)}/5"
                         if k != "drift" else
                         f"{statistics.median(x[0] for x in vals):+.2f} | {sum(k not in x['misses'] for x in xs)}/5")
        t = V[L]["t448"][k]
        md.append(f"| {SC.LABEL[k]} | {SC.fmt(k, t)} | " + " | ".join(cells) + " |")
md += ["", "Graph: `t562.svg` (`scripts/t562_report.py`)."]
reading = out / "reading.md"
(out / "t562.md").write_text("\n".join(md) + "\n" + ("\n" + reading.read_text() if reading.exists() else ""))
print("\n".join(md))

PW, PH, TOP, GAP = 330, 190, 110, 76
LEFT = {"B": 70, "A": 480}
svg = dg.Svg(860)
dg.caption(svg, 16, 24, "Raising only the lift between prefix and suffix halves",
           "Exploratory. One line per seed: same tables and deck at every dose. Dashed line: the Voynich.")
dg.legend(svg, 840, 62, [(f"seed {s}", dg.SERIES[i]) for i, s in enumerate(SEEDS)])
PANELS = (("Edge MI excess between words", "edge MI excess (bits)", lambda y: y["gates"]["edge"], "{:.2f}"),
          ("R: edge over within-word coupling", "R", lambda y: y["t448"]["R"], "{:.2f}"),
          ("Split share of one-off word types", "split share", lambda y: y["split"], "{:.0%}"))
for p, (title, label, f, yfmt) in enumerate(PANELS):
    top = TOP + p * (PH + GAP)
    hi = max([f(x) for x in R["runs"].values()] + [f(V[L]) for L in "AB"]) * 1.08
    for L in "BA":
        x0 = LEFT[L]
        svg.text(x0, top - 8, f"{title}, section {L}", size=11, fill=dg.INK)
        X, Y = dg.axes(svg, x0, top, PW, PH, (-.01, .21), (0, hi), "inner lift chance p_h", label,
                       xfmt=lambda v: f"{v:.2f}", yfmt=lambda v, yfmt=yfmt: yfmt.format(v))
        y = Y(f(V[L]))
        svg.add(f'<line x1="{x0}" y1="{y:.1f}" x2="{x0 + PW}" y2="{y:.1f}" stroke="{dg.INK}" stroke-width="2" '
                f'stroke-dasharray="6 4"/>')
        svg.text(x0 + (6 if p == 2 else PW - 2), y - 5, f"Voynich {L} {yfmt.format(f(V[L])) if p == 2 else f'{f(V[L]):.3f}'}", size=10,
                 fill=dg.INK, anchor="start" if p == 2 else "end")
        for i, s in enumerate(SEEDS):
            pts = [(X(ph), Y(f(run(L, ph, s)))) for ph in DOSES]
            for a, b in zip(pts, pts[1:]): svg.line(*a, *b, dg.SERIES[i], 1.5)
            for ph, (px, py) in zip(DOSES, pts):
                dg.marker(svg, "circle", px, py, dg.SERIES[i], f"seed {s}, section {L}, p_h {ph}: {f(run(L, ph, s)):.4f}")
height = dg.footnote(svg, ["scripts/t562_inner_lift_dose.py", "Latin Bible, first 56,000 letters", "seeds 770-774"],
                     dg.host_specs(), ["control failed: one text read under 99%, so this decides nothing", "not a blind design"], TOP + 3 * (PH + GAP) - 20,
                     "github.com/nmoinvaz/voynich-log")
(out / "t562.svg").write_text(svg.finish(height))
