"""T568 report and graph from t568.json. Usage: t568_report.py REPO BIBLES WORK DL OUTDIR (results/t568)"""
import json, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as dg  # noqa: E402

out = Path(sys.argv[5]); R = json.load(open(out / "t568.json"))
assert R["controls_ok"], "controls failed: not scoring"
T = {k: v for k, v in R["texts"].items() if k.startswith("T535")}; V = R["texts"]["Voynich B"]
SH = R["shuffled"]; med = statistics.median
lab = lambda c: "space" if c == " " else c
syms = sorted(set().union(*(t["parts"] for t in T.values()), V["parts"]))
get = lambda P, c, k: P[c][k] if c in P else 0.0
mp = lambda c, k: med(get(t["parts"], c, k) for t in T.values())
vp = lambda c, k: get(V["parts"], c, k)
gap = {c: mp(c, "part") - vp(c, "part") for c in syms}
top = sorted(syms, key=lambda c: -gap[c])[:10]
tot_t, tot_v = med(t["h2"] for t in T.values()), V["h2"]
total_gap = tot_t - tot_v
sum_gap = sum(gap.values()); held = sum(gap[c] for c in top)
pos = [c for c in syms if gap[c] > 0]; neg_sum = sum(g for g in gap.values() if g < 0)


def nxt(P_list, c):
    probs = {}
    for P in P_list:
        for b, p in (P[c]["next"] if c in P else []): probs.setdefault(b, []).append(p)
    m = {b: med(v + [0.0] * (len(P_list) - len(v))) for b, v in probs.items()}
    return ", ".join(f"{lab(b)} {p:.0%}" for b, p in sorted(m.items(), key=lambda x: -x[1])[:3])


md = ["## T568: which symbols carry the cipher's excess h2", "",
      "T535 B verdict texts (seeds 610-614) against Voynich B, h2 over characters with a space after each word and line "
      "(`gates.h2`). Each symbol's part is p(c) * H(next | c); the parts sum to h2. Descriptive, no verdict. "
      "Plan: `plan.md`; controls: `controls.md` (all passed).", "",
      "### Totals", "",
      "| Quantity | Bits |", "|---|---:|",
      f"| T535 B h2, median of five | {tot_t:.3f} |", f"| Voynich B h2 | {tot_v:.3f} |", f"| Gap (median of sums) | {total_gap:+.3f} |",
      f"| Sum of per-symbol median gaps | {sum_gap:+.3f} |",
      f"| Symbols with a positive gap | {len(pos)} of {len(syms)} |", f"| Sum of the negative gaps | {neg_sum:+.3f} |",
      f"| Sum of the ten largest gaps | {held:+.3f} |", "",
      f"The ten symbols hold **{held / total_gap:.0%}** of the median gap ({held / sum_gap:.0%} of the sum of per-symbol medians).", "",
      "### Reading aids (fixed in the plan)", "",
      "| Share of the gap if spread... | Ten symbols' share |", "|---|---:|",
      f"| evenly over the {len(syms)} symbols | {10 / len(syms):.0%} |",
      f"| in proportion to the Voynich part | {sum(vp(c, 'part') for c in top) / tot_v:.0%} |",
      f"| in proportion to T535's own part | {sum(mp(c, 'part') for c in top) / tot_t:.0%} |",
      f"| observed | {held / total_gap:.0%} |", "",
      "The ten are picked for having the largest gaps, so the observed share is above a chance split by construction; compare it with the first row only loosely.", "",
      "### The ten symbols with the largest excess part", "",
      "Median over the five T535 texts for T535 columns. Gap = T535 part - Voynich part. Top next symbols are the three "
      "most likely successors with their probability.", "",
      "| Rank | Symbol | Gap | Share of gap | T535 count | Voynich count | T535 p(c) | Voynich p(c) | T535 H(next\\|c) | Voynich H(next\\|c) | T535 part | Voynich part | T535 next | Voynich next |",
      "|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|"]
for i, c in enumerate(top, 1):
    md.append(f"| {i} | {lab(c)} | {gap[c]:+.3f} | {gap[c] / total_gap:.1%} | {mp(c, 'count'):,.0f} | {vp(c, 'count'):,.0f} | "
              f"{mp(c, 'p'):.1%} | {vp(c, 'p'):.1%} | {mp(c, 'H'):.3f} | {vp(c, 'H'):.3f} | {mp(c, 'part'):.3f} | {vp(c, 'part'):.3f} | "
              f"{nxt([t['parts'] for t in T.values()], c)} | {nxt([V['parts']], c)} |")
md += ["", "### Gap per seed (the ten symbols' share)", "", "| Text | h2 | Gap to Voynich | Ten symbols' gap | Share | This text's own ten, shared with the median ten |", "|---|---:|---:|---:|---:|---:|"]
for k, t in T.items():
    g = sum(get(t["parts"], c, "part") - vp(c, "part") for c in top)
    own = sorted(syms, key=lambda c: -(get(t["parts"], c, "part") - vp(c, "part")))[:10]
    md.append(f"| {k} | {t['h2']:.3f} | {t['h2'] - tot_v:+.3f} | {g:+.3f} | {g / (t['h2'] - tot_v):.0%} | {len(set(own) & set(top))} of 10 |")
md += ["", "### Every symbol, by gap", "", "| Symbol | Gap | T535 part | Voynich part | T535 p(c) | Voynich p(c) |", "|---|---:|---:|---:|---:|---:|"]
md += [f"| {lab(c)} | {gap[c]:+.3f} | {mp(c, 'part'):.3f} | {vp(c, 'part'):.3f} | {mp(c, 'p'):.1%} | {vp(c, 'p'):.1%} |"
       for c in sorted(syms, key=lambda c: -gap[c])]
a, b = SH["T535 610"], SH["Voynich B"]; r = R["texts"]["T535 610"]
sg = lambda P, c: get(P, c, "part")
md += ["", "### Word-internal order: shuffled within word (seed 568)", "",
       "Letters of each word shuffled; word lengths, letter counts and p(c) unchanged. The part left after shuffling is what "
       "word boundaries and word length alone give; real minus shuffled is what word-internal order removes.", "",
       "| Text | h2 real | h2 shuffled | 20 further shuffles, mean (range) |", "|---|---:|---:|---|",
       f"| T535 610 | {r['h2']:.3f} | {a['h2']:.3f} | {a['stab']['mean']:.3f} ({a['stab']['min']:.3f} to {a['stab']['max']:.3f}) |",
       f"| Voynich B | {tot_v:.3f} | {b['h2']:.3f} | {b['stab']['mean']:.3f} ({b['stab']['min']:.3f} to {b['stab']['max']:.3f}) |", "",
       "| Symbol | T535 610 real | T535 610 shuffled | T535 610 order effect | Voynich real | Voynich shuffled | Voynich order effect | Gap real | Gap shuffled |",
       "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
for c in top:
    x, y, u, v = sg(r["parts"], c), sg(a["parts"], c), vp(c, "part"), sg(b["parts"], c)
    md.append(f"| {lab(c)} | {x:.3f} | {y:.3f} | {x - y:+.3f} | {u:.3f} | {v:.3f} | {u - v:+.3f} | {x - u:+.3f} | {y - v:+.3f} |")
gx, gy = sum(sg(r["parts"], c) - vp(c, "part") for c in top), sum(sg(a["parts"], c) - sg(b["parts"], c) for c in top)
md += ["", f"Ten symbols, T535 610 against Voynich: gap {gx:+.3f} real, {gy:+.3f} shuffled "
       f"(whole text: {r['h2'] - tot_v:+.3f} real, {a['h2'] - b['h2']:+.3f} shuffled)."]
md += ["", "### Frequency or spread (exploratory, chosen after seeing the ten)", "",
       "Gap = (p_T - p_V) * H_V + p_T * (H_T - H_V): the first term is the symbol being used more or less often, the second is its successor being less predictable.", "",
       "| Symbol | Gap | Frequency term | Spread term |", "|---|---:|---:|---:|"]
fq = lambda c: (mp(c, "p") - vp(c, "p")) * vp(c, "H"); sp = lambda c: mp(c, "p") * (mp(c, "H") - vp(c, "H"))
md += [f"| {lab(c)} | {gap[c]:+.3f} | {fq(c):+.3f} | {sp(c):+.3f} |" for c in top]
md.append(f"| ten symbols | {held:+.3f} | {sum(map(fq, top)):+.3f} | {sum(map(sp, top)):+.3f} |")
md += ["", "(Terms are from the median p and H, so they sum to the gap only approximately.)",
       "", "## Result (rule in `plan.md`)", "", "Descriptive, no verdict.", "", "Graph: `t568.svg` (`scripts/t568_report.py`)."]
reading = out / "reading.md"
if reading.exists(): md += ["", reading.read_text().rstrip()]
(out / "t568.md").write_text("\n".join(md) + "\n")
print("\n".join(md))

ROW, PX, W, TOP = 34, 120, 640, 118
svg = dg.Svg(900)
dg.caption(svg, 16, 24, "Where T535 B's excess h2 sits: each symbol's part, T535 against the Voynich (top ten gaps)",
           "Part = p(c) * H(next | c), in bits. Circles: the five T535 texts. Square: Voynich. The line runs from the Voynich to the T535 median; the label is the gap.")
dg.legend(svg, 880, 62, [("T535 B", dg.SERIES[0]), ("Voynich B", dg.SERIES[1])])
allv = [get(t["parts"], c, "part") for t in T.values() for c in top] + [vp(c, "part") for c in top]
lo, hi = 0, max(allv) * 1.12
X, Y = dg.axes(svg, PX, TOP, W, ROW * 10, (lo, hi), (9.5, -.5), "part of h2 (bits)", "symbol", xfmt=lambda v: f"{v:.2f}", yfmt=lambda v: "")
for n, c in enumerate(top):
    svg.text(PX - 8, Y(n) + 4, lab(c), size=12, fill=dg.INK, anchor="end")
    svg.line(X(vp(c, "part")), Y(n), X(mp(c, "part")), Y(n), dg.INK_SOFT, 1.5)
    for k, t in T.items(): dg.marker(svg, "circle", X(get(t["parts"], c, "part")), Y(n), dg.SERIES[0], f"{k} {lab(c)}: {get(t['parts'], c, 'part'):.3f}")
    dg.marker(svg, "square", X(vp(c, "part")), Y(n), dg.SERIES[1], f"Voynich B {lab(c)}: {vp(c, 'part'):.3f} bits")
    svg.text(X(max(mp(c, "part"), vp(c, "part"))) + 10, Y(n) + 4, f"{gap[c]:+.3f} ({gap[c] / total_gap:.0%})", size=10, fill=dg.INK)
svg.text(PX + W, TOP - 10, f"ten symbols: {held / total_gap:.0%} of the {total_gap:.3f}-bit gap", size=11, fill=dg.INK, anchor="end")
height = dg.footnote(svg, ["scripts/t568_h2_parts.py, scripts/t568_report.py", "T535 B verdict texts, seeds 610-614", "Voynich B: ZL, Currier B"],
                     dg.host_specs(), [], TOP + ROW * 10 + 46, "github.com/nmoinvaz/voynich-log")
(out / "t568.svg").write_text(svg.finish(height))
