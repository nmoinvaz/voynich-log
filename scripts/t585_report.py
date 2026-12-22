"""T585 tables and graph. Usage: t585_report.py results/t585 REPO BIBLES DL"""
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
RES = json.loads((out / "t585.json").read_text())
med, voy, runs, mi = statistics.median, RES["voynich"], RES["runs"], RES["predicted"]
TABLES = "alpha beta1 beta2 beta3 gamma1 gamma2".split()
SEEDS = range(920, 925)
old = {k: json.loads((out.parent / f"{k}/{k}.json").read_text())["runs"] for k in ("t571", "t576")}


def arm_runs(a, L="B"):
    e, t = a.split("_")
    if e == "y": return [old["t571"][f"{t}_{L}_seed{s}"] for s in range(840, 845)]
    if e == "r" and not (a == "r_gamma2" and L.endswith("new")): return [old["t576"][f"{a}_{L}_seed{s}"] for s in range(860, 865)]
    return [runs[f"{a}_{L[0]}_seed{s}"] for s in SEEDS]


NEW = [f"{e}_{t}" for e in "nl" for t in TABLES]
SEEN = [f"{e}_{t}" for e in "yr" for t in TABLES]
R2ARMS = {"n_alpha", "l_beta1", "y_gamma1", "r_beta1"}
label = lambda a: f"{a[0]} to {a[2:]}" + (" (r2)" if a in R2ARMS else "")
gate = lambda x: x["gates"]["edge"]
trait = lambda k: (lambda x: x["t448"][k][0] if k == "drift" else x["t448"][k])
fmts = {"edge": "{:+.3f}", "R": "{:.3f}", "reset": "{:.2f}", "wordmi": "{:+.3f}", "near": "{:+.1%}", "oneedit": "{:.1%}",
        "halves": "{:+.3f}", "drift": "{:+.2f}", "types": "{:,.0f}", "MF": "{:+.3f}", "CV": "{:+.3f}", "Rlast": "{:+.3f}"}
reader = lambda xs: f"{min(x['recovered'] for x in xs):.2%}"
misses = lambda xs: med(len(x["misses"]) for x in xs)
vb = voy["B"]["gates"]["edge"]
rho = RES["rho"]
ex = [("r_gamma2", "Bnew", "B, r to gamma2"), ("r_gamma2", "Anew", "A, r to gamma2"), ("n_alpha", "A", "A, r2")]

md = ["## T585: can each chart's coupling be predicted from the tables?", "",
      "T535's scribe (six tables, s 2, q .70 in B) with one chart entry changed. Predicted MI(ending class; next first glyph) "
      "comes from the table data, the deck and T535 B seed 610's ending frequencies (plan.md). Plaintext: Latin Bible, "
      "`vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used. New arms use seeds 920-924.", "",
      f"Verdict: **{RES['verdict']}**. Over the 12 new arms, B edge excess has Spearman rho {rho['new']:+.2f} with predicted MI "
      f"({rho['new_distinct']:+.2f} over the 11 distinct texts).", "",
      "Exploratory, on arms already seen:", "",
      "| Arms | Spearman rho |", "|---|---:|",
      *(f"| {n} | {rho[k]:+.2f} |" for n, k in (("T571 y (6)", "y"), ("T576 r (6)", "r"), ("seen (12)", "seen"), ("all (24)", "all"))),
      "", "### Predicted MI and B edge excess per arm", "",
      "| Arm | Seeds | Predicted MI | B edge, median | Per seed | Edge MI (T448) | R | Misses, median | Reader, lowest |",
      "|---|---|---:|---:|---|---:|---:|---:|---:|"]
for a in NEW + SEEN:
    xs = arm_runs(a)
    seeds = "840-844" if a[0] == "y" else "860-864" if a[0] == "r" else "920-924"
    md.append(f"| {label(a)} | {seeds} | {mi[a]:.4f} | {med(map(gate, xs)):+.3f} | {', '.join(f'{gate(x):+.3f}' for x in xs)} | "
              f"{med(map(trait('edge'), xs)):+.3f} | {med(map(trait('R'), xs)):.3f} | {misses(xs):g} | {reader(xs)} |")
md.append(f"| Voynich B | - | - | {vb:+.3f} | - | {voy['B']['t448']['edge']:+.3f} | {voy['B']['t448']['R']:.3f} | - | - |")

md += ["", "### r to gamma2 on fresh seeds 920-924 (exploratory)", "",
       "| Text | Edge excess (gates) | Edge MI (T448) | R | Misses, median | Edge in band | R in band | Reader, lowest |",
       "|---|---:|---:|---:|---:|---:|---:|---:|"]
for a, L, n in ex:
    xs, t = arm_runs(a, L), voy[L[0]]["t448"]
    band = [sum(SC.match(k, x["t448"][k], t[k]) for x in xs) for k in ("edge", "R")]
    md.append(f"| {n} | {med(map(gate, xs)):+.3f} | {med(map(trait('edge'), xs)):+.3f} | {med(map(trait('R'), xs)):.3f} | "
              f"{misses(xs):g} | {band[0]}/5 | {band[1]}/5 | {reader(xs)} |")
for L in "AB":
    t = voy[L]
    md.append(f"| Voynich {L} | {t['gates']['edge']:+.3f} | {t['t448']['edge']:+.3f} | {t['t448']['R']:.3f} | - | - | - | - |")
mm = RES["median_misses"]
bg, ag = mm["r_gamma2_B"], mm["r_gamma2_A"]
inband = all(SC.match(k, med(map(trait(k), arm_runs("r_gamma2", L + "new"))), voy[L]["t448"][k]) for L in "AB" for k in ("edge", "R"))
md += ["", f"Median misses: B {bg:g}, A {ag:g}. T535's plan (B at most 2, A at most 3): **{'met' if bg <= 2 and ag <= 3 else 'not met'}**. "
       f"The task's stricter line (B at most 1, A at most 2, median edge and R in band): "
       f"**{'met' if bg <= 1 and ag <= 2 and inband else 'not met'}**.",
       "", "Per seed: " + "; ".join(f"{n}: " + " / ".join(", ".join(x["misses"]) or "none" for x in arm_runs(a, L)) for a, L, n in ex) + "."]

cols = [(a, "B", label(a)) for a in NEW] + ex
md += ["", "### The 12 T448 traits, median of five seeds", "",
       "| Text | " + " | ".join(SC.LABEL[k] for k in T448.KEYS) + " | Missed |", "|---|" + "---:|" * (len(T448.KEYS) + 1)]
for L in "BA":
    md.append(f"| Voynich {L} | " + " | ".join(fmts[k].format(trait(k)(voy[L])) for k in T448.KEYS) + " | - |")
for a, L, n in cols:
    xs = arm_runs(a, L)
    md.append(f"| {n} | " + " | ".join(fmts[k].format(med(map(trait(k), xs))) for k in T448.KEYS) + f" | {misses(xs):g} |")
md += ["", "The seen arms' traits are in `results/t571/t571.md` and `results/t576/t576.md`. Per-seed miss lists are in `t585.json`."]
notes = out / "reading.md"
if notes.exists(): md += ["", notes.read_text().rstrip()]
(out / "t585.md").write_text("\n".join(md) + "\n")
print("\n".join(md))

NC, LC, SEENC = dg.SERIES[0], dg.SERIES[1], dg.SERIES[-1]
svg = dg.Svg(860)
dg.caption(svg, 16, 24, "Junction coupling against the MI predicted from the tables",
           "Section B, T535's scribe, one chart entry changed. Markers: median of five seeds. Dashed: Voynich B.")
dg.legend(svg, 840, 62, [("n entry (new)", NC), ("l entry (new)", LC), ("y and r entries (seen)", SEENC)])
x, y, w, h = 76, 92, 720, 440
ys = [med(map(gate, arm_runs(a))) for a in NEW + SEEN] + [vb]
X, Y = dg.axes(svg, x, y, w, h, (.14, .29), (.9 * min(ys), 1.08 * max(ys)),
               "predicted MI(ending class; next first glyph) (bits)", "edge MI excess over shuffled (bits)",
               xfmt="{:.2f}".format, yfmt="{:.2f}".format)
svg.add(f'<line x1="{x}" y1="{Y(vb):.1f}" x2="{x + w}" y2="{Y(vb):.1f}" stroke="{dg.INK}" stroke-width="1.5" stroke-dasharray="6 4"/>')
svg.text(x + 8, Y(vb) - 5, f"Voynich B {vb:+.3f}", size=10, fill=dg.INK)
shape = {"n": "circle", "l": "diamond", "y": "square", "r": "triangle"}
for a in SEEN + NEW:
    m = med(map(gate, arm_runs(a)))
    dg.marker(svg, shape[a[0]], X(mi[a]), Y(m), {"n": NC, "l": LC}.get(a[0], SEENC),
              f"{label(a)}: predicted {mi[a]:.4f}, edge {m:+.3f}")
for a, text, dx, dy in (("r_gamma2", "r to gamma2 (seen)", -30, -30), ("y_beta1", "y to beta1 (seen)", 20, 24),
                        ("n_alpha", "r2", -52, -30)):
    dg.callout(svg, X(mi[a]), Y(med(map(gate, arm_runs(a)))), text, dx, dy)
svg.text(x + w - 8, y + h - 12, f"Spearman rho: new arms {rho['new']:+.2f}, all 24 {rho['all']:+.2f}", size=11, fill=dg.INK, anchor="end")
dg.better_hint(svg, x, y, w, h, "right", label="toward Voynich")
height = dg.footnote(svg, ["scripts/t585_predict_mi.py, t571_y_to_q.py and t576_open_concentration.py", "Latin Bible, first 56,000 letters"],
                     dg.host_specs(), ["square = y entry, triangle = r entry; seen arms come from other seeds"], y + h + 44,
                     "github.com/nmoinvaz/voynich-log")
(out / "t585.svg").write_text(svg.finish(height))
