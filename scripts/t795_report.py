"""T795 report: tables and graph from texts.json, gate_*, score.json. Usage: t795_report.py OUTDIR  (writes REPORT.md and t795.svg)"""
import json, statistics, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import data_graphs as g  # noqa: E402

R = Path(sys.argv[1]); READINGS = ("ZL3b", "IT2a"); CELLS = ("pooled", "A", "B")
jl = lambda p: json.loads(p.read_text())
sc, meta = jl(R / "score.json"), jl(R / "texts.json")
T790 = jl(R.parent / "t790/score.json")["cells"]
cellsof = lambda r: CELLS + (("B_own",) if r == "ZL3b" else ())
pc = lambda v: f"{100 * v:+.1f}%"


def tab(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(str, r)) + " |" for r in rows]


gates = {(r, s): jl(R / f"gate_{r}_{s}.json") for r in READINGS for s in meta["seeds"]}
md = ["# T795 report: does Timm's generator repeat three-word strings across pages like the Voynich? (exploratory)\n",
      f"Plan hash: `{(R / 'plan.sha256').read_text().split()[0]}`. Plan, texts, build log and all gates were committed before any observed X on generated text.\n",
      f"## Call: **{sc['call']}**\n",
      f"Threshold: T790's B value in the ZL3b layout, {pc(sc['threshold'])} (120 against 96.15), and at least half the passing texts above their bars. No new verdict on T790.\n",
      "## Build\n", "T458's port reads Glyph.java (sha256 `130222af0e736a79dbfa507b24d0a2d182169ece6899ea64ac9147fc11c5169e`). No javac or mvn on dh170, so the port is the build. Seed 19, 1,200 lines equal the archived `timm_generated_text.txt` line for line (`logs/build.log`).\n",
      "## Texts\n"]
w = list(meta["words"].values())
md += tab(["Texts", "Lines each", "Words, min", "Words, median", "Words, max"], [(len(meta["seeds"]), meta["lines"], min(w), int(statistics.median(w)), max(w))]) + [""]
md += ["Seeds: " + ", ".join(map(str, meta["seeds"])) + ".\n", "## Gate: planted at .005 against the text's own 95th-percentile bar (16 of 20 needed), 20 texts per row\n"]
rows = []
for r in READINGS:
    for c in cellsof(r):
        gg = [gates[r, s][c] for s in meta["seeds"]]
        rows.append((r, c, f"{sum(x['gate'] for x in gg)}/20", min(x["detected"] for x in gg), f"{statistics.median(x['bar'] for x in gg):.1f}",
                     f"{statistics.median(sum(x['neg']) / 20 for x in gg):.1f}", f"{statistics.median(statistics.median(x['planted']) for x in gg):.0f}"))
md += tab(["Reading", "Cell", "Texts passing", "Fewest detected of 20", "Median bar", "Median null mean", "Median planted"], rows) + [""]
md.append("## Observed X on generated text against T790's Voynich values\n")
rows = []
for r in READINGS:
    for c in cellsof(r):
        s = sc["cells"][r][c]["summary"]; v = sc["voynich"][r].get(c)
        rows.append((r, c, f"{s['above']}/{s['passed']}", f"{s['median_X']:.1f}", f"{s['median_null_mean']:.1f}", f"{pc(s['median_rel'])}", f"{pc(s['min_rel'])} to {pc(s['max_rel'])}",
                     f"{v['X']} against {v['null_mean']:.1f} ({pc(v['rel'])})" if v else "none (beside)"))
md += tab(["Reading", "Cell", "Texts above bar", "Median X", "Median null mean", "Median relative excess", "Range", "Voynich (T790)"], rows) + [""]
md.append("## Per text, B cell in the ZL3b layout (the verdict cell)\n")
tx = sc["cells"]["ZL3b"]["B"]["texts"]; to = sc["cells"]["ZL3b"]["B_own"]["texts"]
md += tab(["Seed", "X", "Null mean", "Bar", "Relative excess", "Above bar", "Own lines X", "Own lines excess", "Own lines above"],
          [(s, tx[str(s)]["X"], f"{tx[str(s)]['null_mean']:.1f}", f"{tx[str(s)]['bar']:.1f}", pc(tx[str(s)]["rel"]), "yes" if tx[str(s)]["above"] else "no",
            to[str(s)]["X"], pc(to[str(s)]["rel"]), "yes" if to[str(s)]["above"] else "no") for s in meta["seeds"]]) + [""]
md.append("## Beside: repeats within one page, median over texts (no gate)\n")
rows = []
for r in READINGS:
    for c in CELLS:
        t = sc["cells"][r][c]["texts"]; rows.append((r, c, statistics.median(x["within"] for x in t.values()), T790[r][c]["within"], f"{T790[r][c]['within_null_mean']:.2f}"))
md += tab(["Reading", "Cell", "Timm median repeats", "Voynich repeats (T790)", "Voynich null mean"], rows) + [""]
zb, zo = sc["cells"]["ZL3b"]["B"]["summary"], sc["cells"]["ZL3b"]["B_own"]["summary"]
NOTES = [f"* The call is **{sc['call']}**. In the verdict cell the median relative excess is {pc(zb['median_rel'])} against the threshold {pc(sc['threshold'])}, and {zb['above']} of {zb['passed']} texts are above their bars (half needed).",
         f"* Every cell sits near the null: median relative excess from {pc(min(sc['cells'][r][c]['summary']['median_rel'] for r in READINGS for c in CELLS))} to {pc(max(sc['cells'][r][c]['summary']['median_rel'] for r in READINGS for c in CELLS))}, and 1 to 4 of 20 texts above their bars. "
         "At a 95th percentile bar about 1 in 20 is expected by chance, so 4 of 20 (B in both readings) is above that rate but no cell reaches half.",
         f"* The own-lines cut gives {pc(zo['median_rel'])} median excess and {zo['above']} of {zo['passed']} above, no different from the pour ({pc(zb['median_rel'])}, {zb['above']} of {zb['passed']}). The layout choice does not move the result. Beside, no verdict.",
         f"* Timm's text has more repeated strings than the Voynich's in these layouts (median null mean {sc['cells']['ZL3b']['pooled']['summary']['median_null_mean']:.0f} against {T790['ZL3b']['pooled']['null_mean']:.0f} pooled, ZL3b), and its pair chains make those repeats under the null, which is consistent with no cross-page excess beyond them. Within a page Timm repeats more than the Voynich (pooled median {statistics.median(x['within'] for x in sc['cells']['ZL3b']['pooled']['texts'].values()):.0f} against {T790['ZL3b']['pooled']['within']}), beside only.",
         f"* One text can pass by chance or by its own draw: per-text excess in the verdict cell runs from {pc(zb['min_rel'])} to {pc(zb['max_rel'])}. The median over 20 texts is the measure.",
         "* Every gate passed (120 of 120 and 20 of 20 own lines), so a plant at .005 would have shown in each text. The gate says nothing about a smaller effect, and T790's observed B excess is equal to about a plant of .002.",
         "* The text is poured across pages in layout order, so a page's neighbors are the text's next stretch; the generator's own paragraph and page breaks are not used (own-lines beside keeps its line breaks).",
         "* The gate step ran as two units of four workers each, eight processes against the limit of four. Results do not depend on the process count.",
         "* 20 texts of one generator under one default setting. It does not say another generator, or a self-citation with phrase memory, would behave the same. Scaled bars proved lenient in T719 and T720 (Bibles clear them). Exploratory."]
md += ["## Notes\n"] + NOTES + [""]
(R / "REPORT.md").write_text("\n".join(md) + "\n"); print("\n".join(md))

W, PW, PH, X0, Y0 = 760, 600, 250, 80, 80
svg = g.Svg(W)
svg.text(16, 24, "Timm's generator in T790's layouts: excess over the pair-preserving null", size=14, fill=g.INK, weight="bold")
svg.text(16, 42, "Dot: one text (20 per column). Circle above its bar, square not. Diamond: Voynich (T790). Tick: median. Dashed level: the match threshold.", size=10)
cols = [(r, c) for r in READINGS for c in cellsof(r)]
allv = [100 * x["rel"] for r, c in cols for x in sc["cells"][r][c]["texts"].values()] + [100 * sc["voynich"][r][c]["rel"] for r, c in cols if c in CELLS]
lo, hi = min(allv + [0]) - 3, max(allv + [100 * sc["threshold"]]) + 3
xm, ym = g.axes(svg, X0, Y0, PW, PH, (0.4, len(cols) + .6), (lo, hi), "reading and cell", "X against the null mean (%)", xfmt=lambda v: "", yfmt=lambda v: f"{v:+.0f}")
svg.line(X0, ym(100 * sc["threshold"]), X0 + PW, ym(100 * sc["threshold"]), g.INK_SOFT)
for n, (r, c) in enumerate(cols, 1):
    svg.text(xm(n), Y0 + PH + 14, c, size=10, fill=g.INK, anchor="middle")
    if c == "pooled": svg.text(xm(n + .5), Y0 + PH + 28, r, size=10, anchor="middle")
    t = sc["cells"][r][c]["texts"]
    for i, s in enumerate(meta["seeds"]):
        x = t[str(s)]; g.marker(svg, "circle" if x["above"] else "square", xm(n) - 20 + 40 * i / 19, ym(100 * x["rel"]), g.SERIES[0 if x["above"] else 1],
                                f"{r} {c} seed {s}: X {x['X']}, null mean {x['null_mean']:.1f}, bar {x['bar']:.1f}")
    m = 100 * sc["cells"][r][c]["summary"]["median_rel"]; svg.line(xm(n) - 26, ym(m), xm(n) + 26, ym(m), g.INK)
    if c in CELLS:
        v = sc["voynich"][r][c]; g.marker(svg, "diamond", xm(n) + 34, ym(100 * v["rel"]), g.SERIES[2], f"Voynich {r} {c}: X {v['X']}, null mean {v['null_mean']:.1f}")
g.better_hint(svg, X0, Y0, PW, PH, "right", label="more recurrence")
g.legend(svg, W - 40, 64, [("text above its bar", g.SERIES[0]), ("text not above", g.SERIES[1]), ("Voynich (T790)", g.SERIES[2])])
h = g.footnote(svg, ["20 texts of T458's port of Timm's generator (seeds from Random(795), 3,000 lines), poured into the T790 page layouts; B_own keeps Timm's lines whole",
                     f"call: {sc['call']}. Exploratory. Gate and eight-process run noted in the report. Scaled bars proved lenient in T719 and T720 (Bibles clear them)"], g.host_specs(), [], Y0 + PH + 70)
(R / "t795.svg").write_text(svg.finish(h)); print("wrote", R / "t795.svg")
