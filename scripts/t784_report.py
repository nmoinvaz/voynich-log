"""T784 report: tables and graph from counts_*, gate_*, score_*. Usage: t784_report.py OUTDIR  (writes REPORT.md and t784.svg)"""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import data_graphs as g  # noqa: E402

R = Path(sys.argv[1]); READINGS = ("ZL3b", "IT2a"); CELLS = ("pooled", "1/A", "2/B")
jl = lambda p: json.loads(p.read_text())


def tab(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(str, r)) + " |" for r in rows]


sc = {r: jl(R / f"score_{r}.json") for r in READINGS}; cn = {r: jl(R / f"counts_{r}.json") for r in READINGS}
gt = {(r, b, c): jl(R / f"gate_{r}_{b}_{c.replace('/', '')}.json") for r in READINGS for b in (1, 2) for c in CELLS}
md = ["# T784 report: do adjacent paragraphs on a page match in size? (exploratory)\n",
      f"Plan hash: `{(R / 'plan.sha256').read_text().split()[0]}`. Plan, counts and both bases' gates were committed before any observed count.\n",
      "## Calls\n"]
md += tab(["Reading", "Call"], [(r, f"**{sc[r]['call']}**") for r in READINGS]) + [""]
md.append("## Counts\n")
md += tab(["Reading", "Cell", "Pages", "Pairs", "Pairs two apart", "Strata", "Base 1 pools (pages alone)", "Base 2 pools (pages alone)"],
          [(r, c, d["pages"], d["pairs"], d["pairs_two_apart"], d["strata"], f"{d['base1_pools']} ({d['base1_pages_alone']})", f"{d['base2_pools']} ({d['base2_pages_alone']})")
           for r in READINGS for c, d in cn[r].items()]) + [""]
md.append("## Gate: planted at q .15 against the 95th percentile of 20 bases (16 of 20 needed)\n")
md += tab(["Reading", "Base", "Cell", "Pairs", "Bar", "Null mean", "Planted median", "Detected", "Gate"],
          [(r, b, c, gt[r, b, c]["pairs"], f"{gt[r, b, c]['bar']:.1f}", f"{sum(gt[r, b, c]['neg']) / 20:.1f}", f"{sorted(gt[r, b, c]['planted'])[10]:.0f}",
            f"{gt[r, b, c]['detected']}/20", "pass" if gt[r, b, c]["gate"] else "fail") for r in READINGS for b in (2, 1) for c in CELLS]) + [""]
md.append("## Observed adjacent pairs with equal line counts\n")
rows = []
for r in READINGS:
    for c in CELLS:
        s = sc[r]["cells"][c]
        for b in (1, 2):
            x = s[f"base{b}"]
            rows.append((r, c, f"base {b}", s["pairs"], s["lag1"], f"{x['null_mean']:.1f}", f"{x['bar']:.1f}", f"{s['lag1'] - x['null_mean']:+.1f}", "present" if x["present"] else "not present"))
md += tab(["Reading", "Cell", "Base", "Pairs", "Equal pairs", "Null mean", "Bar (95th pct)", "Excess over null mean", "Against the bar"], rows) + [""]
md.append("## Beside: paragraphs two apart on a page (no plant, no gate)\n")
rows = []
for r in READINGS:
    for c in CELLS:
        s = sc[r]["cells"][c]
        for b in (1, 2):
            x = s[f"base{b}"]
            rows.append((r, c, f"base {b}", cn[r][c]["pairs_two_apart"], s["lag2"], f"{x['bar_two_apart']:.1f}", "above" if x["two_apart_present"] else "below"))
md += tab(["Reading", "Cell", "Base", "Pairs two apart", "Equal pairs", "Bar (95th pct)", "Against the bar"], rows) + [""]
NOTES = ["* Both readings give **page scale**: pooled and hand 1 A are present under base 1 (+12.1 and +11.8 over the null mean in ZL3b, +12.7 and +10.8 in IT2a) and not under base 2 (+5.0 and +5.4, +4.2 and +4.6). Hand 2 B is not present under base 1 in either reading.",
         "* ZL3b pooled under base 2 misses its bar by 0.45 (43 against 43.45). The bar is the 95th percentile of 20 bases, a coarse cut. The call follows the rule. The excess over the base 2 mean is positive in every cell (+2.8 to +5.4), so a smaller planned-block effect than the planted q .15 is not excluded. The gate says only that q .15 would have shown.",
         "* IT2a hand 2 B is present under base 2 only (18 against 17.0). By the call order it is not a call.",
         "* Base 2 leaves a page alone in its (stratum, bin) with its own sizes: 10 of 131 pooled pages in ZL3b and 11 of 136 in IT2a. That makes base 2 slightly conservative. ZL3b hand 1 A base 2 passed the gate at the edge (16 of 20).",
         "* Pairs two apart (the only dose check): above the bar under both bases in ZL3b pooled and hand 1 A and in IT2a hand 1 A, below in hand 2 B in both readings, and mixed in IT2a pooled. It does not separate planned blocks from page scale.",
         "* The registered counts (43 of 251 pairs, 46 of 282) are far below the unstratified count seen before the rule was fixed (111 of 530). Quire 20 and section clustering carried most of that.",
         "* Pairs are 251 (ZL3b) and 282 (IT2a), not the 268 and 300 of the proposal: the fixed rule drops pages with `$H=@` or no `$L`.",
         "* Scaled bars proved lenient in T719 and T720 (Bibles clear them). No Bible control applies to a layout count with no text."]
md += ["## Notes\n"] + NOTES + [""]
(R / "REPORT.md").write_text("\n".join(md) + "\n"); print("\n".join(md))

W, PW, PH, X0 = 760, 300, 210, 70
svg = g.Svg(W)
svg.text(16, 24, "Adjacent paragraphs of equal size, against both exchange bases", size=14, fill=g.INK, weight="bold")
svg.text(16, 42, "Dot: observed equal pairs. Line: 95th percentile of 20 bases. Grey tick: base mean. Diamond marks a cell whose gate passed (all do).", size=10)
cols = [(c, b) for c in CELLS for b in (1, 2)]
for pi, r in enumerate(READINGS):
    vals = [sc[r]["cells"][c]["lag1"] for c, b in cols] + [sc[r]["cells"][c][f"base{b}"]["bar"] for c, b in cols]
    lo, hi = 0, max(vals) * 1.12; x0 = X0 + pi * (PW + 80); y0 = 80
    xm, ym = g.axes(svg, x0, y0, PW, PH, (0.4, 6.6), (lo, hi), "cell and base", "adjacent pairs with equal line counts", xfmt=lambda v: "", yfmt=lambda v: f"{v:.0f}")
    svg.text(x0, y0 - 8, r, size=12, fill=g.INK, weight="bold")
    for i, (c, b) in enumerate(cols, 1):
        s = sc[r]["cells"][c]; x = s[f"base{b}"]
        svg.text(xm(i), y0 + PH + 16, c, size=10, fill=g.INK, anchor="middle"); svg.text(xm(i), y0 + PH + 28, f"base {b}", size=9, anchor="middle")
        svg.line(xm(i) - 20, ym(x["bar"]), xm(i) + 20, ym(x["bar"]), g.INK)
        svg.line(xm(i) - 12, ym(x["null_mean"]), xm(i) + 12, ym(x["null_mean"]), g.INK_SOFT)
        g.marker(svg, "diamond", xm(i), ym(s["lag1"]), g.SERIES[0 if x["present"] else 1],
                 f"{r} {c} base {b}: {s['lag1']} equal of {s['pairs']} pairs, bar {x['bar']:.1f}, null mean {x['null_mean']:.1f}")
g.legend(svg, W - 16, 64, [("above its bar", g.SERIES[0]), ("not above its bar", g.SERIES[1])])
h = g.footnote(svg, ["ZL3b-n and IT2a-n, hands from $H, quire 20 out; base 1 exchanges sizes within hand x language x illustration, base 2 within the same total-lines bin",
                     f"calls: ZL3b {sc['ZL3b']['call']}, IT2a {sc['IT2a']['call']}. Exploratory. Scaled bars proved lenient in T719 and T720 (Bibles clear them)"], g.host_specs(), [], 80 + PH + 70)
(R / "t784.svg").write_text(svg.finish(h)); print("wrote", R / "t784.svg")
