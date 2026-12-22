"""T805 report: tables and graph from calib_*, gate_*, placebo_*, score.json. Usage: t805_report.py OUTDIR  (writes REPORT.md and t805.svg)"""
import json, statistics, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import data_graphs as g  # noqa: E402

R = Path(sys.argv[1]); READINGS = ("ZL3b", "IT2a")
jl = lambda p: json.loads(p.read_text())
sc = jl(R / "score.json"); gt = {r: jl(R / f"gate_{r}.json") for r in READINGS}; pl = {r: jl(R / f"placebo_{r}.json") for r in READINGS}
mean = lambda v: sum(v) / len(v); sd = statistics.pstdev; med = statistics.median
ratios = lambda xs, ds: [x / d for x, d in zip(xs, ds)]
nullr = {r: ratios(gt[r]["neg"]["X"], gt[r]["neg"]["D"]) for r in READINGS}
plr = {(r, k): [p["X"] / p["D"] for p in gt[r][k]["planted"]] for r in READINGS for k in ("conc", "spread")}
ob = sc["readings"]


def tab(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(str, r)) + " |" for r in rows]


pv = {r: sum(x >= ob[r]["R"]["R"] for x in nullr[r]) / len(nullr[r]) for r in READINGS}
md = ["# T805 report: is B's three-word excess carried by a few strings or many? (exploratory)\n",
      f"Plan hash: `{(R / 'plan.sha256').read_text().split()[0]}`. Plan, plant sizes, both gates and both placebos were committed before any observed B R.\n",
      f"## Call: **{sc['call']}**\n",
      f"R is not above its bar in either reading, and every gate and placebo passed. The margin is thin: the observed R sits {100 * (ob['ZL3b']['R']['R'] / ob['ZL3b']['R']['null_mean'] - 1):.1f}% (ZL3b) and {100 * (ob['IT2a']['R']['R'] / ob['IT2a']['R']['null_mean'] - 1):.1f}% (IT2a) above the null mean and under the bar by {ob['ZL3b']['R']['bar'] - ob['ZL3b']['R']['R']:.3f} and {ob['IT2a']['R']['bar'] - ob['IT2a']['R']['R']:.3f}. See the notes.\n",
      "## Plant sizes (10 paired bases, Random(8050); target: the filed excess added to X)\n"]
md += tab(["Reading", "Plant", "Target added", "Size", "Added at the size"],
          [(r, k, {"ZL3b": 24, "IT2a": 15}[r], f"rate {gt[r]['calib'][k]['rate']}" if k == "conc" else f"{gt[r]['calib'][k]['count']} strings", f"{gt[r]['calib'][k]['added']:.1f}") for r in READINGS for k in ("conc", "spread")]) + [""]
md.append("## Null: 1,000 Eulerian-trail bases per reading, B cell\n")
md += tab(["Reading", "X mean", "D mean", "R mean", "R sd", "R bar (95th pct)"],
          [(r, f"{mean(gt[r]['neg']['X']):.1f}", f"{mean(gt[r]['neg']['D']):.1f}", f"{mean(nullr[r]):.3f}", f"{sd(nullr[r]):.3f}", f"{gt[r]['bar']:.3f}") for r in READINGS]) + [""]
md.append("## Gate: 20 planted bases per plant, 16 of 20 needed\n")
md += tab(["Reading", "Plant", "Passes when", "Found", "Gate", "Median planted R", "Median planted X", "Added to X (mean)"],
          [(r, k, "R above bar" if k == "conc" else "R not above bar", f"{gt[r][k]['detected']}/20", "pass" if gt[r][k]["gate"] else "fail", f"{med(plr[r, k]):.3f}",
            f"{med(p['X'] for p in gt[r][k]['planted']):.0f}", f"{gt[r][k]['added']:+.1f}") for r in READINGS for k in ("conc", "spread")]) + [""]
md.append("## Placebo A: A's pages against A's own null (R must not be above its bar)\n")
md += tab(["Reading", "X", "D", "R", "Null mean R", "Bar", "Above"], [(r, pl[r]["A"]["X"], pl[r]["A"]["D"], f"{pl[r]['A']['X'] / pl[r]['A']['D']:.3f}", f"{pl[r]['A']['null_mean']:.3f}", f"{pl[r]['A']['bar']:.3f}", "yes" if pl[r]["A"]["above"] else "no") for r in READINGS]) + [""]
md.append("## Placebo Timm: T795's 20 texts in the B layout, each against its own 1,000 bases (at most 3 of 20 above)\n")
md += tab(["Reading", "Texts above bar", "Median R", "Median null mean R", "Median bar", "Result"],
          [(r, f"{sum(t['above'] for t in pl[r]['timm'])}/20", f"{med(t['X'] / t['D'] for t in pl[r]['timm']):.3f}", f"{med(t['null_mean'] for t in pl[r]['timm']):.3f}", f"{med(t['bar'] for t in pl[r]['timm']):.3f}",
            "pass" if sum(t["above"] for t in pl[r]["timm"]) <= 3 else "fail") for r in READINGS]) + [""]
md += tab(["Seed", "ZL3b R", "ZL3b bar", "ZL3b above", "IT2a R", "IT2a bar", "IT2a above"],
          [(a["seed"], f"{a['X'] / a['D']:.3f}", f"{a['bar']:.3f}", "yes" if a["above"] else "no", f"{b['X'] / b['D']:.3f}", f"{b['bar']:.3f}", "yes" if b["above"] else "no") for a, b in zip(pl["ZL3b"]["timm"], pl["IT2a"]["timm"])]) + [""]
md.append("## Observed B\n")
md += tab(["Reading", "X", "D", "R", "Null mean R", "Bar", "R over null mean", "Null bases with R at or above", "Against the bar"],
          [(r, ob[r]["R"]["X"], ob[r]["R"]["D"], f"{ob[r]['R']['R']:.3f}", f"{ob[r]['R']['null_mean']:.3f}", f"{ob[r]['R']['bar']:.3f}", f"{100 * (ob[r]['R']['R'] / ob[r]['R']['null_mean'] - 1):+.1f}%",
            f"{100 * pv[r]:.1f}%", "above" if ob[r]["R"]["above"] else "not above") for r in READINGS]) + [""]
md.append("## Beside: no gate, no verdict\n")
md += tab(["Reading", "Statistic", "Observed", "Null mean", "Bar (95th pct)"],
          [(r, nm, ob[r][k]["obs"], f"{ob[r][k]['null_mean']:.1f}", f"{ob[r][k]['bar']:.1f}") for r in READINGS for k, nm in (("top5", "slots of the five commonest strings"), ("rep", "slots of one word repeated"))]) + [""]
z, i = ob["ZL3b"]["R"], ob["IT2a"]["R"]
rg = {k: (min(v), max(v)) for k, v in plr.items()}; zt, it = ob["ZL3b"]["top5"], ob["IT2a"]["top5"]
NOTES = [f"* The call is **{sc['call']}** by the rule: R is not above its bar in either reading. It is a call of no detected concentration, not proof of spread. The observed R ({z['R']:.3f}, {i['R']:.3f}) sits above the null mean ({z['null_mean']:.3f}, {i['null_mean']:.3f}) in both readings, {100 * pv['ZL3b']:.1f}% and {100 * pv['IT2a']:.1f}% of null bases reach it, and it is {z['bar'] - z['R']:.3f} (ZL3b) and {i['bar'] - i['R']:.3f} (IT2a) under the bar.",
         f"* Where the plants put R: the concentrated plant gives {rg['ZL3b', 'conc'][0]:.2f} to {rg['ZL3b', 'conc'][1]:.2f} (ZL3b) and {rg['IT2a', 'conc'][0]:.2f} to {rg['IT2a', 'conc'][1]:.2f} (IT2a), found in {gt['ZL3b']['conc']['detected']} and {gt['IT2a']['conc']['detected']} of 20 against bars of {gt['ZL3b']['bar']:.2f} and {gt['IT2a']['bar']:.2f}; the spread plant gives {rg['ZL3b', 'spread'][0]:.2f} to {rg['ZL3b', 'spread'][1]:.2f} and {rg['IT2a', 'spread'][0]:.2f} to {rg['IT2a', 'spread'][1]:.2f}, under the bar in {gt['ZL3b']['spread']['detected']} and {gt['IT2a']['spread']['detected']} of 20. The observed R is above all 20 spread plants in both readings. In ZL3b it falls between the two ranges. In IT2a it falls inside the concentrated range, {i['bar'] - i['R']:.3f} under the bar. The data are not clearly on the spread side; they are not found on the concentrated side either. IT2a's concentrated gate passed with 17 of 20, 1 above the 16 needed.",
         f"* The excess is about 24 (ZL3b) and 15 (IT2a) slots in a total X of {z['X']} and {i['X']}. Against a null sd of {sd(nullr['ZL3b']):.3f} and {sd(nullr['IT2a']):.3f}, the concentrated plant moves R by {med(plr['ZL3b', 'conc']) - mean(nullr['ZL3b']):+.2f} and {med(plr['IT2a', 'conc']) - mean(nullr['IT2a']):+.2f} (medians) and the spread plant by {med(plr['ZL3b', 'spread']) - mean(nullr['ZL3b']):+.2f} and {med(plr['IT2a', 'spread']) - mean(nullr['IT2a']):+.2f}. The gate shows the two extremes (3 strings against {gt['ZL3b']['calib']['spread']['count']} and {gt['IT2a']['calib']['spread']['count']} single copies). An excess of intermediate concentration, for example 6 strings, was not planted and is not separated from either.",
         f"* Placebos held: Timm's texts, which carry no cross-page excess (F886), put R above its bar in {sum(t['above'] for t in pl['ZL3b']['timm'])} and {sum(t['above'] for t in pl['IT2a']['timm'])} of 20 (3 allowed), and A is not above its bar in either reading (R {pl['ZL3b']['A']['X'] / pl['ZL3b']['A']['D']:.3f} against {pl['ZL3b']['A']['bar']:.3f}; {pl['IT2a']['A']['X'] / pl['IT2a']['A']['D']:.3f} against {pl['IT2a']['A']['bar']:.3f}). The placebos could have failed on real text and did not. They show R is quiet on real text with no excess; they do not show it is sensitive to a small one.",
         f"* Beside, no verdict: the five commonest cross-page strings hold {zt['obs']} (ZL3b) and {it['obs']} (IT2a) of the slots, against null means of {zt['null_mean']:.1f} and {it['null_mean']:.1f} and bars of {zt['bar']:.0f} and {it['bar']:.0f}: {'above' if zt['obs'] > zt['bar'] else 'at or under'} the bar in ZL3b and {'above' if it['obs'] > it['bar'] else 'at or under'} it in IT2a. Slots of one word repeated: {ob['ZL3b']['rep']['obs']} and {ob['IT2a']['rep']['obs']} against null means {ob['ZL3b']['rep']['null_mean']:.1f} and {ob['IT2a']['rep']['null_mean']:.1f} and bars of {ob['ZL3b']['rep']['bar']:.0f} and {ob['IT2a']['rep']['bar']:.0f}: not above.",
         "* Interpretation stays out of the call. Many strings fits ordinary words and short phrases recurring across pages, a shared session, topic or exemplar spreading across the pages of a quire (F893 put the excess in the same-quire class, descriptively), or chance. Formula, copying, session and topic are not told apart.",
         "* The optional string-swap placebo was not run (plan fill 5).",
         "* Exploratory. B only; the bar is a 95th percentile of 1,000 bases. Scaled bars proved lenient in T719 and T720 (Bibles clear them)."]
md += ["## Notes\n"] + NOTES + [""]
(R / "REPORT.md").write_text("\n".join(md) + "\n"); print("\n".join(md))

W, PW, PH, X0, Y0 = 760, 280, 230, 70, 90
svg = g.Svg(W)
svg.text(16, 24, "B's cross-page strings: slots per distinct string, observed against null and plants", size=14, fill=g.INK, weight="bold")
svg.text(16, 42, "Diamond: observed. Grey tick: null mean. Line: 95th-percentile bar. Circle: median concentrated plant. Square: median spread plant.", size=10)
for pi, r in enumerate(READINGS):
    x0 = X0 + pi * (PW + 100); vals = [ob[r]["R"]["R"], gt[r]["bar"], med(plr[r, "conc"]), med(plr[r, "spread"]), mean(nullr[r])] + plr[r, "conc"] + plr[r, "spread"]
    lo, hi = min(vals) - .1, max(vals) + .1
    xm, ym = g.axes(svg, x0, Y0, PW, PH, (0.4, 1.6), (lo, hi), "reading", "slots per distinct string (R)", xfmt=lambda v: "", yfmt=lambda v: f"{v:.1f}")
    svg.text(x0, Y0 - 8, r, size=12, fill=g.INK, weight="bold")
    xc = xm(1)
    svg.line(xc - 100, ym(gt[r]["bar"]), xc + 100, ym(gt[r]["bar"]), g.INK)
    svg.line(xc - 70, ym(mean(nullr[r])), xc + 70, ym(mean(nullr[r])), g.INK_SOFT)
    for j, v in enumerate(plr[r, "conc"]): g.marker(svg, "circle", xc - 80 + 8 * (j % 10), ym(v), g.SERIES[2], f"{r} concentrated plant {j + 1}: R {v:.3f}")
    for j, v in enumerate(plr[r, "spread"]): g.marker(svg, "square", xc + 0 + 8 * (j % 10), ym(v), g.SERIES[3], f"{r} spread plant {j + 1}: R {v:.3f}")
    g.marker(svg, "diamond", xc - 100, ym(ob[r]["R"]["R"]), g.SERIES[1], f"{r} observed B: R {ob[r]['R']['R']:.3f} (X {ob[r]['R']['X']}, D {ob[r]['R']['D']}), null mean {ob[r]['R']['null_mean']:.3f}, bar {gt[r]['bar']:.3f}")
g.legend(svg, W - 40, 64, [("observed (not above bar)", g.SERIES[1]), ("concentrated plant (20)", g.SERIES[2]), ("spread plant (20)", g.SERIES[3])])
h = g.footnote(svg, ["ZL3b-n and IT2a-n, T790's B cell (59 pages); 1,000 Eulerian-trail bases per reading; 20 planted bases per plant at the filed excess (ZL +24, IT2a +15)",
                     f"call: {sc['call']} (R not above its bar in both readings; all gates and placebos passed). Exploratory. Scaled bars proved lenient in T719 and T720 (Bibles clear them)"], g.host_specs(), [], Y0 + PH + 70)
(R / "t805.svg").write_text(svg.finish(h)); print("wrote", R / "t805.svg")
