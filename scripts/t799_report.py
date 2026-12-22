"""T799 report: tables and graph from calib_*, gate_*, score.json. Usage: t799_report.py OUTDIR  (writes REPORT.md and t799.svg)"""
import json, statistics, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import data_graphs as g  # noqa: E402

R = Path(sys.argv[1]); READINGS = ("ZL3b", "IT2a"); MAIN = ("same", "other"); BESIDE = ("sheet", "other_hand", "other_section")
jl = lambda p: json.loads(p.read_text())
sc = jl(R / "score.json"); gt = {r: jl(R / f"gate_{r}.json") for r in READINGS}; cb = {r: jl(R / f"calib_{r}.json") for r in READINGS}
NAME = dict(same="same quire", other="other quire", sheet="same sheet", other_hand="other quire, same hand", other_section="other quire, same section")
mean = lambda v: sum(v) / len(v); sd = statistics.pstdev


def tab(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(str, r)) + " |" for r in rows]


md = ["# T799 report: does B's three-word excess sit within quires or across them? (exploratory)\n",
      f"Plan hash: `{(R / 'plan.sha256').read_text().split()[0]}`. Plan, plant rates and both gates were committed before any observed class count. The issue's 200 bases became 1,000 before anything was observed.\n",
      f"## Call: **{sc['call']}**\n",
      "Both plants miss their gate in both readings, so by the rule no call is made. The observed counts below are descriptive only.\n",
      "## Plant rates (10 paired bases, Random(7990); target: the issue's excess added to the cross-page slot total)\n"]
md += tab(["Reading", "Plant", "Target added", "Rate", "Added at the rate"], [(r, k, {"ZL3b": 24, "IT2a": 15}[r], cb[r][k]["rate"], f"{cb[r][k]['added']:.1f}") for r in READINGS for k in ("local", "wide")]) + [""]
md.append("## Null: 1,000 Eulerian-trail bases per reading\n")
md += tab(["Reading", "Class", "Null mean", "Null sd", "Bar (95th pct)"], [(r, NAME[c], f"{mean(gt[r]['neg'][c]):.1f}", f"{sd(gt[r]['neg'][c]):.1f}", f"{gt[r]['bar'][c]:.1f}") for r in READINGS for c in MAIN + BESIDE]) + [""]
md.append("## Gate: 20 planted bases per plant, 16 of 20 needed\n")
rows = []
for r in READINGS:
    for k, need in (("local", "X_same above its bar"), ("wide", "X_other above its bar and X_same not")):
        d = gt[r][k]; pl = d["planted"]
        rows.append((r, k, need, f"{d['detected']}/20", "pass" if d["gate"] else "fail", sum(p["same"] > gt[r]["bar"]["same"] for p in pl), sum(p["other"] > gt[r]["bar"]["other"] for p in pl),
                     f"{d['added']['same']:+.1f}", f"{d['added']['other']:+.1f}"))
md += tab(["Reading", "Plant", "Passes when", "Detected", "Gate", "Planted with X_same above bar", "Planted with X_other above bar", "Added to same (mean)", "Added to other (mean)"], rows) + [""]
md.append("## Observed classes (descriptive; no call)\n")
rows = []
for r in READINGS:
    for c in MAIN + BESIDE:
        x = sc["readings"][r]["classes"][c]
        rows.append((r, NAME[c], x["X"], f"{x['null_mean']:.1f}", f"{x['bar']:.1f}", f"{x['E']:+.1f}", "above" if x["above"] else "not above", "main" if c in MAIN else "beside"))
md += tab(["Reading", "Class", "X", "Null mean", "Bar", "E", "Against the bar", "Kind"], rows) + [""]
z, i = sc["readings"]["ZL3b"]["classes"], sc["readings"]["IT2a"]["classes"]
NOTES = [f"* **Untestable.** The book-wide plant is found jointly (X_other above, X_same not) in {gt['ZL3b']['wide']['detected']} of 20 (ZL3b) and {gt['IT2a']['wide']['detected']} of 20 (IT2a); the local plant in {gt['ZL3b']['local']['detected']} of 20 and {gt['IT2a']['local']['detected']} of 20. Nothing here separates the classes at the size the issue set.",
         f"* Why the book-wide gate fails: the null puts {mean(gt['ZL3b']['neg']['same']) / (mean(gt['ZL3b']['neg']['same']) + mean(gt['ZL3b']['neg']['other'])):.0%} of recurring slots in the same-quire class (a slot is same quire if any partner shares its quire, and quire M alone holds 20 of 59 pages). A book-wide plant of the excess size therefore adds {gt['ZL3b']['wide']['added']['same']:+.1f} to same and {gt['ZL3b']['wide']['added']['other']:+.1f} to other in ZL3b, and the same class has the larger spread ({sd(gt['ZL3b']['neg']['same']):.1f} against {sd(gt['ZL3b']['neg']['other']):.1f}), so it often clears its bar too.",
         f"* The local gate is near the edge in ZL3b ({gt['ZL3b']['local']['detected']} of 20, 16 needed) and far from it in IT2a ({gt['IT2a']['local']['detected']} of 20): the IT2a excess is +15 against a same-quire spread of {sd(gt['IT2a']['neg']['same']):.1f}, and the plant added {gt['IT2a']['local']['added']['same']:+.1f} to same.",
         f"* Descriptive only: in both readings the whole observed excess is in the same-quire class (E {z['same']['E']:+.1f} ZL3b, {i['same']['E']:+.1f} IT2a, both above their bars) and the other-quire class is at or below its null ({z['other']['E']:+.1f}, {i['other']['E']:+.1f}). The totals match T790's B excess ({z['same']['X'] + z['other']['X']} and {i['same']['X'] + i['other']['X']}; the script asserts it). This is the pattern a same-quire call would have had, but it cannot be called: the gate shows that a book-wide excess of this size would also leave E_same above its bar about half the time in ZL3b ({sum(p['same'] > gt['ZL3b']['bar']['same'] for p in gt['ZL3b']['wide']['planted'])} of 20).",
         "* Beside, no gate, no verdict: same sheet is above its bar in IT2a and at it in ZL3b; other quire with the same hand, and within the same section, are at or below their nulls.",
         "* Quire M holds all 19 B pages of section B (and one T page), so on M's pages same quire is also same section; herbal quires D, E, F, G, H and Q hold 32 section-H pages. The classes cannot separate quire from section on M, and the other-section beside is mostly one herbal quire against another. Copying, one writing session, topic and phrase memory are not told apart by anything here.",
         "* A design that could answer: per-quire excess with each quire's own null (E by quire), or a plant that holds the same-quire share of pairs equal to the null's. Not run.",
         "* Exploratory. B only; the quire partner rule (any partner in the quire) makes the same-quire class large by construction. Scaled bars proved lenient in T719 and T720 (Bibles clear them)."]
md += ["## Notes\n"] + NOTES + [""]
(R / "REPORT.md").write_text("\n".join(md) + "\n"); print("\n".join(md))

W, PW, PH, X0, Y0 = 760, 300, 230, 70, 90
svg = g.Svg(W)
svg.text(16, 24, "B's cross-page excess by quire class: observed, null and plants", size=14, fill=g.INK, weight="bold")
svg.text(16, 42, "Diamond: observed. Grey tick: null mean. Line: 95th-percentile bar. Circle: median local plant. Square: median book-wide plant.", size=10)
for pi, r in enumerate(READINGS):
    x0 = X0 + pi * (PW + 80); vals = []
    for c in MAIN:
        vals += [sc["readings"][r]["classes"][c]["X"], gt[r]["bar"][c]] + [statistics.median(p[c] for p in gt[r][k]["planted"]) for k in ("local", "wide")]
    xm, ym = g.axes(svg, x0, Y0, PW, PH, (0.4, 2.6), (0, max(vals) * 1.1), "class", "slots whose string recurs on another page", xfmt=lambda v: "", yfmt=lambda v: f"{v:.0f}")
    svg.text(x0, Y0 - 8, r, size=12, fill=g.INK, weight="bold")
    for n, c in enumerate(MAIN, 1):
        x = sc["readings"][r]["classes"][c]
        svg.text(xm(n), Y0 + PH + 16, NAME[c], size=10, fill=g.INK, anchor="middle")
        svg.line(xm(n) - 40, ym(x["bar"]), xm(n) + 40, ym(x["bar"]), g.INK)
        svg.line(xm(n) - 30, ym(x["null_mean"]), xm(n) + 30, ym(x["null_mean"]), g.INK_SOFT)
        g.marker(svg, "diamond", xm(n), ym(x["X"]), g.SERIES[0 if x["above"] else 1], f"{r} {NAME[c]}: X {x['X']}, null mean {x['null_mean']:.1f}, bar {x['bar']:.1f}")
        for j, (k, shape) in enumerate((("local", "circle"), ("wide", "square"))):
            m = statistics.median(p[c] for p in gt[r][k]["planted"])
            g.marker(svg, shape, xm(n) - 24 + 48 * j, ym(m), g.SERIES[2 + j], f"{r} {k} plant, {NAME[c]}: median {m:.0f}")
g.legend(svg, W - 40, 64, [("observed above bar", g.SERIES[0]), ("observed not above", g.SERIES[1]), ("local plant", g.SERIES[2]), ("book-wide plant", g.SERIES[3])])
h = g.footnote(svg, ["ZL3b-n and IT2a-n, T790's B cell (59 pages); 1,000 Eulerian-trail bases per reading; 20 planted bases per plant at the issue's excess size",
                     f"call: {sc['call']} (both gates fail in both readings). Exploratory. Scaled bars proved lenient in T719 and T720 (Bibles clear them)"], g.host_specs(), [], Y0 + PH + 70)
(R / "t799.svg").write_text(svg.finish(h)); print("wrote", R / "t799.svg")
