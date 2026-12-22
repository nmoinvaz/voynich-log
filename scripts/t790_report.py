"""T790 report: tables and graph from counts_*, gate_*, control_*, score.json. Usage: t790_report.py OUTDIR  (writes REPORT.md and t790.svg)"""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import data_graphs as g  # noqa: E402

R = Path(sys.argv[1]); READINGS = ("ZL3b", "IT2a"); CELLS = ("pooled", "A", "B"); TEXTS = ("bible", "pliny"); RATE = .005
jl = lambda p: json.loads(p.read_text())


def tab(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(str, r)) + " |" for r in rows]


sc = jl(R / "score.json"); cn = {r: jl(R / f"counts_{r}.json") for r in READINGS}
gt = {(r, c): jl(R / f"gate_{r}_{c}.json") for r in READINGS for c in CELLS}
ct = {(r, t, c): jl(R / f"control_{r}_{t}_{c}.json") for r in READINGS for t in TEXTS for c in CELLS}
nm = lambda x: sum(x["neg"]) / len(x["neg"])
pc = lambda v, m: f"{100 * (v - m) / m:+.1f}%"
cells = sc["cells"]
md = ["# T790 report: do three-word strings recur across pages beyond what word pairs make? (exploratory)\n",
      f"Plan hash: `{(R / 'plan.sha256').read_text().split()[0]}`. Plan, counts, gates and both controls were committed before any observed X.\n",
      f"## Call: **{sc['call']}**\n", "## Counts\n"]
md += tab(["Reading", "Cell", "Pages", "Words", "Three-word slots"], [(r, c, d["pages"], d["words"], d["slots"]) for r in READINGS for c, d in cn[r].items()]) + [""]
md.append("## Gate: slots overwritten at .005 by 15 strings, against the 95th percentile of 20 bases (16 of 20 needed)\n")
md += tab(["Reading", "Cell", "Bar", "Null mean", "Planted median", "Detected", "Gate"],
          [(r, c, f"{gt[r, c]['bar']:.1f}", f"{nm(gt[r, c]):.1f}", f"{sorted(gt[r, c]['planted'])[10]:.0f}", f"{gt[r, c]['detected']}/20", "pass" if gt[r, c]["gate"] else "fail")
           for r in READINGS for c in CELLS]) + [""]
md.append("## Controls: Latin text poured into the page layouts, against their own 20 bases\n")
md += tab(["Reading", "Text", "Cell", "Words", "X", "Null mean", "Bar", "X against null mean", "Against the bar"],
          [(r, t, c, ct[r, t, c]["words"], ct[r, t, c]["X"], f"{nm(ct[r, t, c]):.1f}", f"{ct[r, t, c]['bar']:.1f}", pc(ct[r, t, c]["X"], nm(ct[r, t, c])),
            "above" if ct[r, t, c]["present"] else "not above") for r in READINGS for t in TEXTS for c in CELLS]) + [""]
md.append("## Observed X (slots whose three-word string also occurs on another page)\n")
rows = [(r, c, cells[r][c]["X"], f"{cells[r][c]['null_mean']:.1f}", f"{cells[r][c]['bar']:.1f}", pc(cells[r][c]["X"], cells[r][c]["null_mean"]),
         "above" if cells[r][c]["present"] else "not above") for r in READINGS for c in CELLS]
md += tab(["Reading", "Cell", "X", "Null mean", "Bar (95th pct)", "X against null mean", "Against the bar"], rows) + [""]
md.append("## Beside: repeats within one page (no plant, no gate)\n")
md += tab(["Reading", "Cell", "Repeats", "Null mean", "Bar (95th pct)", "Against the bar"],
          [(r, c, cells[r][c]["within"], f"{cells[r][c]['within_null_mean']:.2f}", f"{cells[r][c]['bar_within']:.2f}", "above" if cells[r][c]["within_present"] else "not above")
           for r in READINGS for c in CELLS]) + [""]
md.append("## Beside: excess as a share of the plant (post hoc, descriptive)\n")
eq = {(r, c): (cells[r][c]["X"] - cells[r][c]["null_mean"]) / ((sorted(gt[r, c]["planted"])[10] - nm(gt[r, c])) / RATE) for r in READINGS for c in CELLS}
md += tab(["Reading", "Cell", "Excess slots over the null mean", "Plant rate with the same excess"],
          [(r, c, f"{cells[r][c]['X'] - cells[r][c]['null_mean']:+.1f}", f"{eq[r, c]:+.4f}") for r in READINGS for c in CELLS]) + [""]
z, i = cells["ZL3b"]["pooled"], cells["IT2a"]["pooled"]
marg = [100 * (ct[r, t, "pooled"]["X"] - ct[r, t, "pooled"]["bar"]) / nm(ct[r, t, "pooled"]) for r in READINGS for t in TEXTS]
NOTES = [f"* The call is **{sc['call']}**: pooled ZL3b X is {z['X']} against a bar of {z['bar']:.1f} (null mean {z['null_mean']:.1f}, {pc(z['X'], z['null_mean'])}) and pooled IT2a {i['X']} against {i['bar']:.1f} "
         f"({pc(i['X'], i['null_mean'])}). B is above its bar in both readings (ZL3b {cells['ZL3b']['B']['X']} against {cells['ZL3b']['B']['bar']:.1f}, IT2a {cells['IT2a']['B']['X']} against {cells['IT2a']['B']['bar']:.1f}); A is below in both.",
         f"* The margins are thin: pooled ZL3b clears its bar by {z['X'] - z['bar']:.1f} slots and pooled IT2a by {i['X'] - i['bar']:.1f}. The bar is the 95th percentile of 20 bases, a coarse cut.",
         f"* The excess is small. The planted rate of .005 gave a median near {sorted(gt['ZL3b', 'pooled']['planted'])[10]:.0f} slots in pooled ZL3b; the observed excess equals a plant of about {eq['ZL3b', 'pooled']:.4f} ({eq['ZL3b', 'pooled'] / RATE:.0%} of the gate's), on the order of "
         f"{eq['ZL3b', 'pooled'] * cn['ZL3b']['pooled']['slots']:.0f} slots in {cn['ZL3b']['pooled']['slots']}. The gate shows the test would have seen a plant of .002; it does not say the excess is phrases.",
         "* Both controls clear their bars in every cell and both layouts, so the test sees running Latin. Their excess is about the Voynich's, not larger (Latin Bible pooled ZL3b layout "
         f"{pc(ct['ZL3b', 'bible', 'pooled']['X'], nm(ct['ZL3b', 'bible', 'pooled']))}, Pliny {pc(ct['ZL3b', 'pliny', 'pooled']['X'], nm(ct['ZL3b', 'pliny', 'pooled']))}, against the Voynich's {pc(z['X'], z['null_mean'])}). "
         f"The pooled controls clear their bars by {min(m for m in marg):.0f}% to {max(marg):.0f}% of the null mean; the Voynich's pooled readings clear by {100 * (z['X'] - z['bar']) / z['null_mean']:.0f}% (ZL3b) and {100 * (i['X'] - i['bar']) / i['null_mean']:.0f}% (IT2a).",
         "* The null holds each page's word pairs, so a three-word string that is only a chain of pairs the page already has is not counted. B's excess may be local copying that spans two pages as well as phrase memory; X does not separate them.",
         "* Within-page repeats: pooled is not above its bar in either reading (ZL3b 10 against 11.15, IT2a 9 against 9.15). B is above in ZL3b only. No gate, beside the call.",
         "* A has 114 pages and B 59, and B carries 9,425 of the 17,512 slots. A's X is within 1.5% of the null mean in ZL3b and 7.7% above it in IT2a, below its bar in both. A cell counts as held only if it is above its bar in both readings.",
         "* Timm's generator was not run. T686 made 4,800 lines but did not store them, and rebuilding them means fetching Glyph.java and running T458's port. Skipped under the plan, not scored. Controls start at one random point of each text (Random(790)), so a different start gives a different count.",
         "* Scaled bars proved lenient in T719 and T720 (Bibles clear them). Exploratory."]
md += ["## Notes\n"] + NOTES + [""]
(R / "REPORT.md").write_text("\n".join(md) + "\n"); print("\n".join(md))

W, PW, PH, X0, Y0 = 760, 600, 250, 80, 80
svg = g.Svg(W)
svg.text(16, 24, "Three-word strings that recur across pages, against the pair-preserving null", size=14, fill=g.INK, weight="bold")
svg.text(16, 42, "Dot: observed X against the null mean. Tick: the 95th-percentile bar. Dots over their tick are above the bar. Latin controls use the ZL3b layout.", size=10)
cols = [(c, k) for c in CELLS for k in ("ZL3b", "IT2a", "bible", "pliny")]
def val(c, k):
    if k in READINGS: return cells[k][c]["X"], cells[k][c]["null_mean"], cells[k][c]["bar"], cells[k][c]["present"]
    x = ct["ZL3b", k, c]; return x["X"], nm(x), x["bar"], x["present"]
vv = [val(c, k) for c, k in cols]; pcts = [100 * (x - m) / m for x, m, b, p in vv]; bp = [100 * (b - m) / m for x, m, b, p in vv]
lo, hi = min(pcts + bp + [0]) - 3, max(pcts + bp) * 1.1
xm, ym = g.axes(svg, X0, Y0, PW, PH, (0.4, len(cols) + .6), (lo, hi), "cell and text", "X against the null mean (%)", xfmt=lambda v: "", yfmt=lambda v: f"{v:+.0f}")
for n, ((c, k), (x, m, b, p)) in enumerate(zip(cols, vv), 1):
    svg.text(xm(n), Y0 + PH + 14, k, size=9, anchor="middle"); 
    if k == "IT2a": svg.text(xm(n - .5), Y0 + PH + 28, c, size=10, fill=g.INK, anchor="middle")
    svg.line(xm(n) - 16, ym(100 * (b - m) / m), xm(n) + 16, ym(100 * (b - m) / m), g.INK)
    g.marker(svg, "diamond" if k in READINGS else "circle", xm(n), ym(100 * (x - m) / m), g.SERIES[0 if p else 1], f"{c} {k}: X {x}, null mean {m:.1f}, bar {b:.1f}")
g.better_hint(svg, X0, Y0, PW, PH, "right", label="more recurrence")
g.legend(svg, W - 40, 64, [("above its bar", g.SERIES[0]), ("not above its bar", g.SERIES[1])])
h = g.footnote(svg, ["ZL3b-n and IT2a-n, 173 pages ($L A or B, quire 20 out, 40+ words); null: random Eulerian trail of each page's word pairs; Latin Bible and Pliny 20-27 poured into the ZL3b layout",
                     f"call: {sc['call']}. Exploratory. Scaled bars proved lenient in T719 and T720 (Bibles clear them)"], g.host_specs(), [], Y0 + PH + 70)
(R / "t790.svg").write_text(svg.finish(h)); print("wrote", R / "t790.svg")
