"""T584 tables and graph from t584.json and controls.json. Usage: t584_report.py REPO BIBLES WORK DL OUTDIR (results/t584)"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402

out = Path(sys.argv[5]); R = json.load(open(out / "t584.json")); C = json.load(open(out / "controls.json"))
U = R["units"]; fmt = {"edge": "{:+.3f}", "split": "{:.1%}", "single": "{:.1%}", "types": "{:,.0f}"}
NAME = {"edge": "Edge excess", "split": "Split share", "single": "Singleton share", "types": "Types per 10k"}
iv = lambda x, m: f"{fmt[m].format(x['interval'][m][0])} to {fmt[m].format(x['interval'][m][1])}"
md = ["## T584: do the scribal hands differ in coupling and split share?", "",
      f"Voynich only, ZL3b. Units are (hand, language) cells with at least 3,000 tokens. Bootstrap over pages, 1,000 draws, 90% intervals. "
      f"Types per 10k at {R['nmin']:,} tokens, 200 draws. Plan: `plan.md`; controls: `controls.md`.", "",
      "### Hands", "", "| Hand | Language | Pages | Tokens |", "|---|---|---:|---:|"]
for k, u in U.items(): md.append(f"| {k.split()[0]} | {k.split()[1]} | {u['pages']} | {u['tokens']:,} |")
md += ["", "### Measures with 90% intervals over pages", "", "| Hand | " + " | ".join(NAME[m] for m in NAME) + " |", "|---|" + "---|" * 4]
for k, u in U.items(): md.append(f"| {k} | " + " | ".join(f"{fmt[m].format(u[m])} ({iv(u, m)})" for m in NAME) + " |")
md += ["", "Bootstrap medians against the point estimates (a page drawn twice repeats its words, so singleton and split share sit low):", "",
       "| Hand | " + " | ".join(NAME[m] for m in NAME) + " |", "|---|" + "---:|" * 4]
for k, u in U.items(): md.append(f"| {k} | " + " | ".join(f"{fmt[m].format(u['boot_median'][m])} vs {fmt[m].format(u[m])}" for m in NAME) + " |")
md += ["", "### Rule", "", "| Language | Hands over the floor | Pair | Edge excess intervals | Split share intervals | Result |", "|---|---|---|---|---|---|"]
for L in "AB":
    hs = R["language_hands"][L]
    if not R["pairs"][L]: md.append(f"| {L} | {', '.join(hs)} | none | - | - | {R['language_result'][L]} |")
    for p in R["pairs"][L]:
        md.append(f"| {L} | {', '.join(hs)} | {p['pair'][0]} vs {p['pair'][1]} | {'disjoint' if p['edge']['disjoint'] else 'overlap'} | "
                  f"{'disjoint' if p['split']['disjoint'] else 'overlap'} | {R['language_result'][L]} |")
PERM = (out / "permute.md").read_text()
md += ["", "Under the amended control (`plan.md`), the B pair overlaps on both measures. The registered control 3 failed in run 1 "
       "(`controls_run1_FAILED.md`), so by the rule as registered the verdict is control-failed.", "",
       "**Verdict: control-failed.** Amended-control reading, exploratory: B hands alike on edge excess and split share; A untestable (one hand).", "",
       "Calibration warning: the page bootstrap repeats pages, so the singleton-share and types intervals lie wholly below their point estimates, "
       "and the split interval of 1 A excludes its own point estimate. Overlap of intervals is therefore a weak, size-dependent test. "
       "The edge intervals are narrow enough to separate A from B (positive control) but not a difference of 0.02.", "",
       "### Exploratory (decides nothing)", "",
       "Difference of the two B hands, 90% interval of bootstrap differences (independent resampling of each hand):", "",
       "| Measure | Point difference | 90% interval |", "|---|---:|---|"]
for p in R["pairs"]["B"]:
    for m in ("edge", "split"):
        d = p[m]; lo, hi = d["diff_interval"]
        md.append(f"| {NAME[m]}, {p['pair'][0]} minus {p['pair'][1]} | {fmt[m].format(d['diff_point'])} | {fmt[m].format(lo)} to {fmt[m].format(hi)} |")
md += ["", "Sections inside one hand, as a scale for spread (sub-units may sit under the 3,000-token floor):", "",
       "| Unit | Pages | Tokens | Edge excess | Split share | Singleton share |", "|---|---:|---:|---|---|---|"]
for k, u in R["exploratory"].items():
    md.append(f"| {k} | {u['pages']} | {u['tokens']:,} | {fmt['edge'].format(u['edge'])} ({iv(u, 'edge')}) | "
              f"{fmt['split'].format(u['split'])} ({iv(u, 'split')}) | {fmt['single'].format(u['single'])} ({iv(u, 'single')}) |")
md += ["", "Sub-units are not size-matched (split share falls with fewer tokens), so this is a scale only. Under the same overlap rule, sections inside one hand "
       "(2 B bath against other sections, 1 A herbal against pharma) have disjoint split share intervals.", "", PERM]
(out / "t584.md").write_text("\n".join(md) + "\n"); print("\n".join(md))

svg = dg.Svg(760)
dg.caption(svg, 16, 24, "Do the hands differ? Edge excess and split share by hand",
           "Dot: all tokens of the hand. Bar: 90% interval over pages (1,000 draws).")
names = list(U); COL = {"A": dg.SERIES[0], "B": dg.SERIES[1]}
PX, W, PH = 90, 620, 190
for p, (m, title, lim, yf) in enumerate((("edge", "Edge excess (coupling at word junctions)", None, lambda v: f"{v:.2f}"),
                                         ("split", "Split share of one-off words", None, lambda v: f"{v:.0%}"))):
    top = 90 + p * (PH + 90)
    lo = min(U[k]["interval"][m][0] for k in U); hi = max(U[k]["interval"][m][1] for k in U); pad = (hi - lo) * .15
    svg.text(PX, top - 8, title, size=11, fill=dg.INK)
    X, Y = dg.axes(svg, PX, top, W, PH, (-.6, len(names) - .4), (max(0, lo - pad), hi + pad), "hand and Currier language", title.split(" (")[0], xfmt=lambda v: "", yfmt=yf)
    for i, k in enumerate(names):
        L = k.split()[1]; a, b = U[k]["interval"][m]
        svg.line(X(i), Y(a), X(i), Y(b), COL[L], 3)
        for v in (a, b): svg.line(X(i) - 6, Y(v), X(i) + 6, Y(v), COL[L], 2)
        dg.marker(svg, "circle" if L == "A" else "square", X(i), Y(U[k][m]), COL[L], f"hand {k}: {fmt[m].format(U[k][m])} ({iv(U[k], m)})")
        svg.text(X(i), top + PH + 14, f"hand {k.split()[0]}, {L}", size=11, fill=dg.INK, anchor="middle")
dg.legend(svg, 740, 62, [("Currier A", COL["A"]), ("Currier B", COL["B"])])
height = dg.footnote(svg, ["scripts/t584_hands_coupling.py", "ZL3b, hands from $H", "seed 584"], dg.host_specs(),
                     ["one hand over the floor in A; in B, hand and section are confounded"], 90 + 2 * (PH + 90) - 20, "github.com/nmoinvaz/voynich-log")
(out / "t584.svg").write_text(svg.finish(height))
