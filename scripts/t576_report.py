"""T576 tables and graph. Usage: t576_report.py results/t576 REPO BIBLES DL"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402

out = Path(sys.argv[1]).resolve()
argv, sys.argv = sys.argv, ["", sys.argv[2], sys.argv[3], ".", sys.argv[4]]
import scorecard as SC  # noqa: E402
import t448_abbreviated_latin as T448  # noqa: E402
sys.argv = argv
RES = json.loads((out / "t576.json").read_text())
med, voy, runs, conc, q = statistics.median, RES["voynich"], RES["runs"], RES["concentration"], RES["q_share"]
TABLES, SEEDS = list(conc), range(860, 865)
ARMS = [f"r_{t}" for t in TABLES] + ["noy"]
texts = {(a, L): [runs[f"{a}_{L}_seed{s}"] for s in SEEDS] for a in ARMS for L in "BA"}
name = lambda a: "no y entry" if a == "noy" else f"r to {a[2:]}" + (" (r2)" if a == "r_beta1" else "")
gate = lambda k: (lambda x: x["gates"][k])
trait = lambda k: (lambda x: x["t448"][k][0] if k == "drift" else x["t448"][k])
COLS = [("Edge excess (gates)", gate("edge"), "{:+.3f}"), ("Edge MI (T448)", trait("edge"), "{:+.3f}"), ("R", trait("R"), "{:.3f}"),
        ("Types per 10k", trait("types"), "{:,.0f}"), ("Split share", lambda x: x["split"], "{:.1%}"),
        ("h2 chars", gate("h2c"), "{:.3f}"), ("h2 glyphs", gate("h2g"), "{:.3f}")]


def table(cols, reader=True):
    md = ["| Text | " + " | ".join(c[0] for c in cols) + (" | Reader, lowest |" if reader else " |"),
          "|---|" + "---:|" * (len(cols) + reader)]
    for L in "BA":
        md.append(f"| Voynich {L} | " + " | ".join(f.format(g(voy[L])) for _, g, f in cols) + (" | - |" if reader else " |"))
        md += [f"| {L}, {name(a)} | " + " | ".join(f.format(med(map(g, texts[a, L]))) for _, g, f in cols)
               + (f" | {min(x['recovered'] for x in texts[a, L]):.2%} |" if reader else " |") for a in ARMS]
    return md


rc, rq = RES["rho_conc"], RES["rho_q"]
md = ["## T576: does coupling follow how concentrated a table's openings are?", "",
      "T535's scribe (six tables) with only the chart's r entry changed, and one arm with no y entry. Plaintext: Latin Bible, "
      "`vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used. Medians over seeds 860-864; the reader is the lowest.", "",
      f"Verdict: **{RES['verdict']}**. Over the six r arms, B edge excess has Spearman rho {rc['B']:+.2f} with opening concentration "
      f"and {rq['B']:+.2f} with q share (A, reported only: {rc['A']:+.2f} and {rq['A']:+.2f}). With gamma1 and gamma2 tied, the "
      f"concentration rho is {RES['rho_conc_tied']['B']:+.2f} (A {RES['rho_conc_tied']['A']:+.2f}).", "",
      "### B and A edge excess by the table named", "",
      "| Table | Opening concentration | q share | r to it: B edge | A edge | T571 y to it (exploratory): B edge | A edge |",
      "|---|---:|---:|---:|---:|---:|---:|"]
old = RES["t571_y"]["edge"]
md += [f"| {t} | {conc[t]:.4f} | {q[t]:.1%} | {RES['edge']['B'][f'r_{t}']:+.3f} | {RES['edge']['A'][f'r_{t}']:+.3f} | "
       f"{old['B'][t]:+.3f} | {old['A'][t]:+.3f} |" for t in TABLES]
md += ["", f"T571's y arms against concentration (exploratory, already seen): rho B {RES['t571_y']['rho_conc']['B']:+.2f}, "
       f"A {RES['t571_y']['rho_conc']['A']:+.2f}.",
       f"No y entry: B edge {RES['edge']['B']['noy']:+.3f} ({RES['edge']['B']['noy'] / RES['edge']['B']['r_beta1']:.1%} of r2), "
       f"A {RES['edge']['A']['noy']:+.3f} ({RES['edge']['A']['noy'] / RES['edge']['A']['r_beta1']:.1%} of r2).",
       "", "### Edge excess per seed (860-864)", "", "| Arm | B | A |", "|---|---|---|"]
md += [f"| {name(a)} | " + " | ".join(", ".join(f"{x['gates']['edge']:+.3f}" for x in texts[a, L]) for L in "BA") + " |" for a in ARMS]
md += ["", "### Medians", ""] + table(COLS)
fmts = {"edge": "{:+.3f}", "R": "{:.2f}", "reset": "{:.2f}", "wordmi": "{:+.3f}", "near": "{:+.1%}", "oneedit": "{:.1%}",
        "halves": "{:+.3f}", "drift": "{:+.2f}", "types": "{:,.0f}", "MF": "{:+.3f}", "CV": "{:+.3f}", "Rlast": "{:+.3f}"}
md += ["", "### The 12 T448 traits", ""] + table([(SC.LABEL[k], trait(k), fmts[k]) for k in T448.KEYS], reader=False)
md += ["", "### Traits missed (of 12)", "", "| Text | Median | Per seed |", "|---|---:|---|"]
md += [f"| {L}, {name(a)} | {med(len(x['misses']) for x in texts[a, L]):g} | "
       + "; ".join(", ".join(x["misses"]) or "none" for x in texts[a, L]) + " |" for L in "BA" for a in ARMS]
md += ["", "## Reading (exploratory, decides nothing)", "",
       "- Concentration does not order the arms. alpha, beta3 and beta1, the three least concentrated, couple more on r than gamma1.",
       "- The verdict leans on a near tie: gamma1 and gamma2 differ by 0.000015 in concentration. Tied, the B rho is +0.29, which "
       "would read undecided. Neither reading comes near the .8 that favored needed.",
       "- On the r entry the order runs against the q share. y still goes to gamma1 there, so one possible reason is that sending r "
       "to a q-heavy table blurs which ending a q opening followed, and an o-heavy table (gamma2) keeps the two apart. Not tested.",
       "- gamma2 after r reaches +0.255 in B (Voynich +0.250), above r2.",
       "- With no y entry the coupling is about half of r2's, the same level as y to beta1 in T571 (other seeds)."]
(out / "t576.md").write_text("\n".join(md) + "\n")
print("\n".join(md))

R_COL, Y_COL, NOY = dg.SERIES[0], dg.SERIES[1], RES["edge"]["B"]["noy"]
svg = dg.Svg(860)
dg.caption(svg, 16, 24, "Junction coupling against how concentrated the named table's openings are",
           "Section B, T535's scribe. Markers: median of five seeds; small dots: each seed. Dashed: the Voynich and the arm with no y entry.")
dg.legend(svg, 840, 62, [("r entry changed (T576)", R_COL), ("y entry changed (T571, exploratory)", Y_COL)])
x, y, w, h = 76, 92, 720, 360
old_runs = json.loads((out.parent / "t571/t571.json").read_text())["runs"]
pts = {("r", t): [r["gates"]["edge"] for r in texts[f"r_{t}", "B"]] for t in TABLES}
pts.update({("y", t): [old_runs[f"{t}_B_seed{s}"]["gates"]["edge"] for s in range(840, 845)] for t in TABLES})
values = [v for p in pts.values() for v in p] + [voy["B"]["gates"]["edge"], NOY]
lo, hi = .9 * min(values), 1.08 * max(values)
X, Y = dg.axes(svg, x, y, w, h, (.31, .45), (lo, hi), "opening concentration (1 - normalized first-glyph entropy)",
               "edge MI excess over shuffled (bits)", xfmt="{:.2f}".format, yfmt="{:.2f}".format)
for v, label, col in ((voy["B"]["gates"]["edge"], "Voynich B", dg.INK), (NOY, "no y entry", R_COL)):
    svg.add(f'<line x1="{x}" y1="{Y(v):.1f}" x2="{x + w}" y2="{Y(v):.1f}" stroke="{col}" stroke-width="1.5" stroke-dasharray="6 4"/>')
    svg.text(x + 8, Y(v) - 4, f"{label} {v:+.3f}", size=10, fill=dg.INK)
# gamma1 and gamma2 share an x, so they sit side by side
nudge = {"gamma1": -9, "gamma2": 9}
for (kind, t), vals in pts.items():
    px, col = X(conc[t]) + nudge.get(t, 0), R_COL if kind == "r" else Y_COL
    for v in vals: svg.add(f'<circle cx="{px:.1f}" cy="{Y(v):.1f}" r="2" fill="{dg.INK_SOFT}"/>')
    m = med(vals)
    dg.marker(svg, "circle" if kind == "r" else "square", px, Y(m), col, f"{kind} to {t}: {m:+.3f} at {conc[t]:.4f}")
    anchor = "end" if t == "gamma1" else "start"
    svg.text(px + (-9 if anchor == "end" else 9), Y(m) + 4, f"{kind}→{t}", size=10, fill=dg.INK, anchor=anchor)
dg.better_hint(svg, x, y, w, h, "right", label="toward Voynich")
height = dg.footnote(svg, ["scripts/t576_open_concentration.py and t571_y_to_q.py on T535's scribe", "Latin Bible, first 56,000 letters"],
                     dg.host_specs(), ["not a blind design: the hypothesis came from T571"], y + h + 40, "github.com/nmoinvaz/voynich-log")
(out / "t576.svg").write_text(svg.finish(height))
