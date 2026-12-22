"""T787 report: tables and graph from counts.json, gate_*, score.json. Usage: t787_report.py OUTDIR  (writes REPORT.md and t787.svg)"""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import data_graphs as g  # noqa: E402

R = Path(sys.argv[1]); CELLS = ("pooled", "A", "B")
jl = lambda p: json.loads(p.read_text())


def tab(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(str, r)) + " |" for r in rows]


sc, cn = jl(R / "score.json"), jl(R / "counts.json")
gt = {(b, c): jl(R / f"gate_{b}_{c}.json") for b in (1, 2) for c in CELLS}
pct = lambda s, x: f"{100 * (s - x['null_mean']) / x['null_mean']:+.1f}%"
md = ["# T787 report: do the four pages of one sheet match in text size? (exploratory)\n",
      f"Plan hash: `{(R / 'plan.sha256').read_text().split()[0]}`. Plan, counts and both bases' gates were committed before any observed S.\n",
      f"## Call: **{sc['call']}**\n", "## Counts\n"]
md += tab(["Cell", "Sheets", "Pages", "Lines", "Sheets at position 1 / 2 / 3+", "Base 1 pools (sheets alone)", "Base 2 pools (sheets alone)"],
          [(c, d["sheets"], d["pages"], d["lines"], " / ".join(str(d["positions"].get(k, 0)) for k in "123"),
            f"{d['base1_pools']} ({d['base1_sheets_alone']})", f"{d['base2_pools']} ({d['base2_sheets_alone']})") for c, d in cn.items()]) + [""]
md.append("## Gate: pages moved 25% to the sheet mean, against the 5th percentile of 20 bases (16 of 20 needed)\n")
md += tab(["Base", "Cell", "Sheets", "Bar", "Null mean", "Planted median", "Detected", "Gate"],
          [(b, c, gt[b, c]["sheets"], f"{gt[b, c]['bar']:.1f}", f"{sum(gt[b, c]['neg']) / 20:.1f}", f"{sorted(gt[b, c]['planted'])[10]:.0f}", f"{gt[b, c]['detected']}/20",
            "pass" if gt[b, c]["gate"] else "fail") for b in (2, 1) for c in CELLS]) + [""]
md.append("## Observed S (low = the four pages alike)\n")
rows = [(c, f"base {b}", sc["cells"][c]["sheets"], sc["cells"][c]["S"], f"{sc['cells'][c][f'base{b}']['null_mean']:.1f}", f"{sc['cells'][c][f'base{b}']['bar']:.1f}",
         pct(sc["cells"][c]["S"], sc["cells"][c][f"base{b}"]), "below" if sc["cells"][c][f"base{b}"]["below"] else "not below") for c in CELLS for b in (1, 2)]
md += tab(["Cell", "Base", "Sheets", "S", "Null mean", "Bar (5th pct)", "S against null mean", "Against the bar"], rows) + [""]
md.append("## Beside: S split into same-leaf pairs (2 per sheet) and cross-leaf pairs (4 per sheet)\n")
rows = []
for c in CELLS:
    for b in (1, 2):
        x = sc["cells"][c][f"base{b}"]; s = sc["cells"][c]
        rows.append((c, f"base {b}", "same leaf", s["S_leaf"], f"{x['null_mean_leaf']:.1f}", f"{x['bar_leaf']:.1f}", "below" if x["leaf_below"] else "not below"))
        rows.append((c, f"base {b}", "cross leaf", s["S_cross"], f"{x['null_mean_cross']:.1f}", f"{x['bar_cross']:.1f}", "below" if x["cross_below"] else "not below"))
md += tab(["Cell", "Base", "Pairs", "S part", "Null mean", "Bar (5th pct)", "Against the bar"], rows) + [""]
p = sc["cells"]["pooled"]
NOTES = [f"* Pooled S is {p['S']} against a base 1 bar of {p['base1']['bar']:.1f}: below by {p['base1']['bar'] - p['S']:.1f}, {pct(p['S'], p['base1'])} against the null mean. The bar is a 5th percentile of 20 bases, a coarse cut, and the margin is thin.",
         f"* Base 2 does not hold quire, so its null mixes quires and its bar ({p['base2']['bar']:.0f}) sits far above base 1's ({p['base1']['bar']:.0f}). Pooled S is {pct(p['S'], p['base2'])} against its null mean there. The base 2 pass is the weaker of the two; base 1 is the one that holds quire scale.",
         "* The call follows the issue's order. Cells A and B do not enter it. A is below both bars. B is below the base 2 bar only (its base 1 S of 315 is above the bar of 295.8).",
         "* Same-leaf pairs (2 per sheet) in the pooled cell are not below the base 1 bar (262 against 249.8) while the four cross-leaf pairs are (530 against 543.2). The leaf split has no gate and 26 sheets; do not read it as leaf against cross-leaf.",
         f"* Base 1 leaves {cn['pooled']['base1_sheets_alone']} of 26 sheets alone in their stratum, with their own sizes in every base. Those sheets add the observed S to the null, so base 1 is conservative; base 2 has none alone.",
         "* The 25% plant is a large effect (tuned on the gate: B failed at 15%). A call of sheet means S is below chance at that bar, not that the effect is that size.",
         "* The sheet and position are not separated for the pages' common cause. Pages of one sheet were also laid out around drawings drawn on the same sheet; text size and drawing size are not told apart here.",
         "* Scaled bars proved lenient in T719 and T720 (Bibles clear them). The 5th percentile of 20 bases is a coarse cut."]
md += ["## Notes\n"] + NOTES + [""]
(R / "REPORT.md").write_text("\n".join(md) + "\n"); print("\n".join(md))

W, PW, PH, X0, Y0 = 640, 520, 240, 80, 80
svg = g.Svg(W)
svg.text(16, 24, "Pages of one sheet against both exchange bases", size=14, fill=g.INK, weight="bold")
svg.text(16, 42, "Dot: observed S against the null mean. Tick: the 5th-percentile bar. Dots under their tick are below the bar.", size=10)
cols = [(c, b) for c in CELLS for b in (1, 2)]
vals = [100 * (sc["cells"][c]["S"] - sc["cells"][c][f"base{b}"]["null_mean"]) / sc["cells"][c][f"base{b}"]["null_mean"] for c, b in cols]
bars = [100 * (sc["cells"][c][f"base{b}"]["bar"] - sc["cells"][c][f"base{b}"]["null_mean"]) / sc["cells"][c][f"base{b}"]["null_mean"] for c, b in cols]
lo, hi = min(vals + bars) * 1.15, 4
xm, ym = g.axes(svg, X0, Y0, PW, PH, (0.4, 6.6), (lo, hi), "cell and base", "S against the null mean (%, lower = pages alike)", xfmt=lambda v: "", yfmt=lambda v: f"{v:+.0f}")
for i, ((c, b), v, bar) in enumerate(zip(cols, vals, bars), 1):
    x = sc["cells"][c][f"base{b}"]
    svg.text(xm(i), Y0 + PH + 16, c, size=10, fill=g.INK, anchor="middle"); svg.text(xm(i), Y0 + PH + 28, f"base {b}", size=9, anchor="middle")
    svg.line(xm(i) - 22, ym(bar), xm(i) + 22, ym(bar), g.INK)
    g.marker(svg, "diamond", xm(i), ym(v), g.SERIES[0 if x["below"] else 1], f"{c} base {b}: S {sc['cells'][c]['S']}, null mean {x['null_mean']:.1f}, bar {x['bar']:.1f}")
g.better_hint(svg, X0, Y0, PW, PH, "right", label="more alike", reverse=True)
g.legend(svg, W - 40, 64, [("below its bar", g.SERIES[0]), ("not below its bar", g.SERIES[1])])
h = g.footnote(svg, ["ZL3b-n, 26 sheets (16 A, 10 B), quire 20 and innermost sheets out; base 1 exchanges sizes within quire x hand x language x illustration, base 2 within language x sheet position",
                     f"call: {sc['call']}. Exploratory. Scaled bars proved lenient in T719 and T720 (Bibles clear them)"], g.host_specs(), [], Y0 + PH + 70)
(R / "t787.svg").write_text(svg.finish(h)); print("wrote", R / "t787.svg")
